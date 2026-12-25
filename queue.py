"""
Production queue — the governor drains real work, not synthetic tasks.

Each entry: task_id, objective, required_artifact, priority (P0-P5),
deadline, dependencies, estimated_size, required_capabilities,
authority_requirements, verification_requirements, resource_constraints,
classification (PRODUCTION > VERIFICATION > MAINTENANCE > CHARACTERIZATION
> EXPLORATION).
"""
from __future__ import annotations

import contextlib
import fcntl
import json
import os
import sys
import threading
import time
import uuid
from pathlib import Path

CDIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CDIR))
from contracts import TaskFeatures
from errors import CorruptInput, InputWarning, dropped_count, load_jsonl

QUEUE_PATH = CDIR / "queue.jsonl"

# Latest warnings / dropped-line count from _load()/_load_detailed().
last_warnings: list[InputWarning] = []
last_dropped: int = 0

CLASS_RANK = {"PRODUCTION": 0, "VERIFICATION": 1, "MAINTENANCE": 2,
              "CHARACTERIZATION": 3, "EXPLORATION": 4}

# RT-C7/RT-C15: dispatched is not a terminal state. Valid statuses:
# queued -> claimed -> dispatched -> executing -> completed | failed
# | expired ("blocked" retained for backward compat with existing
# rows; "claimed" added by INX-010 — the CAS claim below is the only
# way out of "queued" in the drain path.)
QUEUE_STATUSES = ("queued", "claimed", "dispatched", "executing",
                  "completed", "failed", "expired", "blocked")

# WAVE5-3 lease design: claim() stamps claimed_at + lease_expires_at
# (epoch seconds). reap_expired() returns expired "claimed" rows to
# "queued" (version bumped = fencing token; a stale owner's later
# _locked_update/renew_claim is refused). "dispatched"/"executing"
# rows are NEVER reaped here — dispatch supervision owns them, and
# requeueing one could double-dispatch. Legacy claimed rows with no
# claimed_at have UNKNOWN age and are never reaped. Owners doing
# long work renew_claim() before expiry.
DEFAULT_CLAIM_TTL_SECONDS = 3600.0


@contextlib.contextmanager
def _lock():
    """The one queue lock. Every read-modify-write (add append, mark,
    claim, reap, _locked_update) holds it; the lock file itself is
    never replaced, so all processes share one lock domain."""
    lock_path = QUEUE_PATH.with_name(QUEUE_PATH.name + ".lock")
    QUEUE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(lock_path, "a") as lock_fh:
        fcntl.flock(lock_fh, fcntl.LOCK_EX)
        yield


def add(objective: str, required_artifact: str = "",
        priority: str = "P2", classification: str = "PRODUCTION",
        task_class: str = "inference", input_size: int = 0,
        extra: dict | None = None) -> dict:
    assert priority in ("P0", "P1", "P2", "P3", "P4", "P5"), priority
    assert classification in CLASS_RANK, classification
    rec = {
        # RT-C16: uuid4-hex ids — ms-timestamp mod 1e8 collided under burst.
        "task_id": f"task-{uuid.uuid4().hex[:12]}",
        "objective": objective,
        "required_artifact": required_artifact,
        "priority": priority,
        "classification": classification,
        "task_class": task_class,
        "input_size": input_size,
        "extra": extra or {},
        "status": "queued",
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    # Append under the queue lock: a concurrent mark/claim rewrite
    # (load -> _save) can no longer lose this row, and vice versa.
    with _lock():
        with open(QUEUE_PATH, "a") as f:
            f.write(json.dumps(rec) + "\n")
            f.flush()
            os.fsync(f.fileno())
    return rec


def _load_detailed() -> tuple[list[dict], list[InputWarning]]:
    """Canonical queue loader: returns (records, warnings).

    Policy (RT-C14):
    - Bad LINES -> skipped, counted, warned (existing behavior, now visible).
    - File-level corruption (undecodable bytes, unreadable) -> raise
      CorruptInput. A file we cannot decode at all is not "some bad lines".
    - MISSING file -> ([], [missing warning]). An empty queue is valid.
    """
    global last_warnings, last_dropped
    records, warnings = load_jsonl(QUEUE_PATH)
    last_warnings = warnings
    last_dropped = dropped_count(warnings)
    return records, warnings


def _load() -> list[dict]:
    """Backward-compatible loader. Warnings stashed on queue.last_warnings;
    dropped-line count on queue.last_dropped / dropped_line_count()."""
    records, _ = _load_detailed()
    return records


def dropped_line_count() -> int:
    """Bad-line count from the most recent _load()."""
    return last_dropped


def _save(recs: list[dict]) -> None:
    """Atomic whole-file save: tmp in same dir -> fsync -> os.replace
    -> dir fsync. A crash leaves the old or the new file, never a
    truncated hybrid. Callers doing read-modify-write MUST hold
    _lock() across load+save (mark/claim/reap/_locked_update do)."""
    QUEUE_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp = QUEUE_PATH.with_name(
        f"{QUEUE_PATH.name}.tmp-{os.getpid()}-{threading.get_ident()}")
    try:
        with open(tmp, "w") as f:
            for r in recs:
                f.write(json.dumps(r) + "\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, QUEUE_PATH)
    except BaseException:
        with contextlib.suppress(FileNotFoundError):
            tmp.unlink()
        raise
    dir_fd = os.open(QUEUE_PATH.parent, os.O_RDONLY)
    try:
        os.fsync(dir_fd)
    finally:
        os.close(dir_fd)


def pending() -> list[dict]:
    """Queued tasks in drain order: classification, then priority."""
    recs = [r for r in _load() if r.get("status") == "queued"]
    recs.sort(key=lambda r: (CLASS_RANK[r["classification"]],
                             r["priority"], r["task_id"]))
    return recs


def to_features(rec: dict) -> TaskFeatures:
    extra = dict(rec.get("extra", {}))
    extra["priority"] = rec["priority"]
    extra["task_id"] = rec["task_id"]
    extra["classification"] = rec["classification"]
    return TaskFeatures(task_class=rec["task_class"],
                        input_size=rec["input_size"], extra=extra)


def _lease_expired(row: dict, now: float) -> bool:
    """True iff a claimed row's lease has lapsed (or is unprovable:
    legacy claimed row with no claimed_at/lease_expires_at has
    UNKNOWN age and cannot prove a live lease — WAVE7 heartbeat
    expiry: expired-but-unreaped is still expired)."""
    expires = row.get("lease_expires_at")
    if expires is None:
        claimed_at = row.get("claimed_at")
        if claimed_at is None:
            return True
        expires = float(claimed_at) + DEFAULT_CLAIM_TTL_SECONDS
    return float(expires) <= now


# WAVE7 mark claimant REQUIRED: every mark names its claimant.
# Anonymous marks (no claimant, tuple form) are refused outright.
# A claimed row (version >= 1 or claimed_by set) additionally
# requires expected_version, claimant == claimed_by, and a live
# lease. A never-claimed queued/blocked row (version 0) may be
# marked by a named claimant, recorded as marked_by; once claimed
# (even if later reaped back to queued) that path closes, so a
# stale batched completion can never overwrite a re-dispatched
# row. Burn now claims its rows at add time and marks fenced.
# Terminal rows (completed/failed/expired) refuse every mark.
_MARK_TRANSITIONS = {
    "queued": ("queued", "blocked", "completed", "failed", "expired"),
    "blocked": ("queued", "blocked", "completed", "failed", "expired"),
    "claimed": ("queued", "blocked", "completed", "failed", "expired"),
    "dispatched": ("completed", "failed", "expired"),
    "executing": ("completed", "failed", "expired"),
    "completed": (),
    "failed": (),
    "expired": (),
}


def _mark_allowed(row: dict, status: str, claimant: str | None,
                  expected_version: int | None,
                  now: float | None = None) -> bool:
    if not claimant:
        return False  # WAVE7: claimant required, no anonymous marks
    cur = row.get("status", "")
    if status not in _MARK_TRANSITIONS.get(cur, ()):
        return False
    version = int(row.get("version", 0))
    if version == 0 and not row.get("claimed_by"):
        # Never-claimed row: named claimant only; a supplied
        # expected_version must still match.
        return cur in ("queued", "blocked") and (
            expected_version is None or expected_version == 0)
    # Claimed (or once-claimed) row: full fence.
    if expected_version is None or version != expected_version:
        return False
    if row.get("claimed_by") != claimant:
        return False
    if _lease_expired(row, time.time() if now is None else now):
        # WAVE8 H2: fence every claimed-by state, not just claimed —
        # dispatched/executing rows with a lapsed lease are exactly
        # where a stale owner could terminal-mark in-flight work.
        return False  # expired lease: owner no longer owns the row
    return True


def mark(task_id: str, status: str, decision_hash: str = "", *,
         claimant: str,
         expected_version: int | None = None) -> bool:
    """Claimant-required fenced status mark. Returns True iff the
    mark was applied (row exists AND transition/fence allowed it)."""
    return mark_many([{"task_id": task_id, "status": status,
                       "decision_hash": decision_hash,
                       "claimant": claimant,
                       "expected_version": expected_version}]) == 1


def mark_many(marks: list) -> int:
    """Batch mark under one lock + one atomic save (burn flush path).
    Items are dicts; claimant is REQUIRED on every item (tuple form
    retired WAVE7 — it cannot carry a claimant and is refused).
    Returns how many marks were APPLIED (refused marks not counted)."""
    norm = []
    for m in marks:
        if isinstance(m, dict):
            norm.append((m["task_id"], m["status"],
                         m.get("decision_hash", ""),
                         m.get("claimant"), m.get("expected_version")))
        else:
            raise ValueError(
                "mark_many tuple form retired: claimant required, "
                f"use dict marks (got {m!r})")
    for _, status, _, _, _ in norm:
        assert status in QUEUE_STATUSES, f"unknown queue status: {status}"
    if not norm:
        return 0
    with _lock():
        recs = _load()
        by_id = {r["task_id"]: r for r in recs}
        applied = 0
        for task_id, status, decision_hash, claimant, exp_ver in norm:
            r = by_id.get(task_id)
            if r is None or not _mark_allowed(r, status, claimant,
                                              exp_ver):
                continue
            r["status"] = status
            r["marked_by"] = claimant
            if decision_hash:
                r["decision_hash"] = decision_hash
            applied += 1
        if applied:
            _save(recs)
        return applied


def claim(task_id: str, claimant: str,
          ttl_seconds: float = DEFAULT_CLAIM_TTL_SECONDS,
          now: float | None = None) -> int | None:
    """CAS claim — org-030 ref-lease-queue adoption (INX-010).

    Mirrors ref-lease-queue's `Store::cas` + `LeaseQueue::claim`:
    the stored row is re-read under the queue file lock, and the
    queued -> claimed transition is written (with `version`
    bumped from the expected version to expected+1) IFF the row
    is still "queued" at that moment. Exactly one competing
    claimant can win a given row; every other claimant gets
    None and moves on. Returns the new version on a win.

    WAVE5-3: the win also stamps claimed_at + lease_expires_at
    (epoch seconds); reap_expired() requeues the row if the
    lease lapses with no dispatch created.
    """
    assert ttl_seconds > 0, ttl_seconds
    now = time.time() if now is None else now
    with _lock():
        recs = _load()
        for r in recs:
            if r["task_id"] == task_id:
                if r.get("status") != "queued":
                    return None
                version = int(r.get("version", 0)) + 1
                r["status"] = "claimed"
                r["version"] = version
                r["claimed_by"] = claimant
                r["claimed_at"] = now
                r["lease_expires_at"] = now + ttl_seconds
                _save(recs)
                return version
        return None


def renew_claim(task_id: str, claimant: str, version: int,
                ttl_seconds: float = DEFAULT_CLAIM_TTL_SECONDS,
                now: float | None = None) -> bool:
    """Extend a live claim lease. Fenced by claimant + version:
    a reaped/re-claimed row refuses the stale owner. WAVE7: an
    EXPIRED lease cannot be renewed even if no reaper has run —
    expiry is the fence, reap is only cleanup; a presumed-dead
    owner cannot resurrect itself."""
    assert ttl_seconds > 0, ttl_seconds
    assert claimant, "renew_claim requires claimant"
    now = time.time() if now is None else now
    with _lock():
        recs = _load()
        for r in recs:
            if r["task_id"] == task_id:
                if (r.get("status") != "claimed"
                        or r.get("claimed_by") != claimant
                        or int(r.get("version", 0)) != version
                        or _lease_expired(r, now)):
                    return False
                r["lease_expires_at"] = now + ttl_seconds
                _save(recs)
                return True
        return False


def reap_expired(now: float | None = None,
                 exclude_task_ids: set[str] | None = None) -> list[str]:
    """Requeue "claimed" rows whose lease has expired (dead owner
    before create_dispatch). Version is bumped so the dead owner's
    fencing token is stale. Rows with no claimed_at (legacy) have
    UNKNOWN age and are left alone; "dispatched"/"executing" rows
    are never touched. `exclude_task_ids` lets drain() protect
    rows that already have an open dispatch. Returns reaped ids."""
    now = time.time() if now is None else now
    exclude = exclude_task_ids or set()
    reaped: list[str] = []
    with _lock():
        recs = _load()
        for r in recs:
            if r.get("status") != "claimed" or r["task_id"] in exclude:
                continue
            claimed_at = r.get("claimed_at")
            if claimed_at is None:
                continue  # legacy row: age UNKNOWN, never reap
            expires = r.get("lease_expires_at",
                            float(claimed_at) + DEFAULT_CLAIM_TTL_SECONDS)
            if float(expires) > now:
                continue
            r["status"] = "queued"
            r["version"] = int(r.get("version", 0)) + 1
            r["claimed_by"] = ""
            r.pop("claimed_at", None)
            r.pop("lease_expires_at", None)
            r["reap_count"] = int(r.get("reap_count", 0)) + 1
            r["last_reaped_at"] = now
            reaped.append(r["task_id"])
        if reaped:
            _save(recs)
    return reaped


def _locked_update(task_id: str, expect_status: str,
                   claimant: str | None,
                   expected_version: int | None = None,
                   **fields) -> bool:
    """CAS-style row update under the queue lock: apply `fields` iff
    the row is still in `expect_status` — and, when given, still
    claimed by `claimant` at `expected_version` (the fencing token
    from claim(); a reaped+re-claimed row refuses the stale owner).
    `version` is the claim generation, left untouched here.
    WAVE7: a claimed row whose lease expired refuses owner updates
    (expiry fences before reap); recovery completion with an open
    dispatch passes allow_expired_lease=True explicitly."""
    allow_expired_lease = fields.pop("allow_expired_lease", False)
    with _lock():
        recs = _load()
        for r in recs:
            if r["task_id"] == task_id:
                if r.get("status") != expect_status:
                    return False
                if claimant is not None \
                        and r.get("claimed_by") != claimant:
                    return False
                if expected_version is not None \
                        and int(r.get("version", 0)) != expected_version:
                    return False
                if (expect_status == "claimed"
                        and not allow_expired_lease
                        and _lease_expired(r, time.time())):
                    return False
                r.update(fields)
                _save(recs)
                return True
        return False


@contextlib.contextmanager
def _claim_heartbeat(task_id: str, claimant: str, version: int,
                     ttl_seconds: float,
                     interval_seconds: float | None = None):
    """WAVE6 production renew caller: while the owner governs (which
    is unbounded vs the claim TTL), a daemon thread renew_claim()s
    every ttl/3. Yields a dict; state["lost"] flips True if a renew
    is refused (reaped/re-claimed/expired) or errors — the owner
    must then NOT create a dispatch or mark the row. WAVE7: the
    interval is clamped below the TTL (an interval >= TTL would
    let the lease lapse between beats), and lost also flips if no
    renew has succeeded within one TTL, even if a later renew
    would succeed (renew_claim now refuses expired leases, so a
    lapsed heartbeat can never resurrect the claim)."""
    interval = interval_seconds or max(0.05, ttl_seconds / 3.0)
    interval = min(interval, max(0.01, ttl_seconds / 3.0))
    state = {"lost": False, "renews": 0}
    stop = threading.Event()
    last_ok = [time.monotonic()]

    def beat():
        while not stop.wait(interval):
            if time.monotonic() - last_ok[0] > ttl_seconds:
                state["lost"] = True
                return
            try:
                ok = renew_claim(task_id, claimant, version,
                                 ttl_seconds=ttl_seconds)
            except Exception:
                ok = False
            if not ok:
                state["lost"] = True
                return
            last_ok[0] = time.monotonic()
            state["renews"] += 1

    t = threading.Thread(target=beat, daemon=True,
                         name=f"claim-heartbeat-{task_id}")
    t.start()
    try:
        yield state
    finally:
        stop.set()
        t.join(timeout=interval + 5)



def drain(governor, limit: int = 10,
          deadline_seconds: int = 4 * 3600,
          claim_ttl_seconds: float = DEFAULT_CLAIM_TTL_SECONDS,
          heartbeat_interval_seconds: float | None = None) -> list[dict]:
    """Governor drains the queue: for each task, govern -> record.
    RT-C7: every dispatched task gets a DispatchRecord (supervision) instead
    of a bare "dispatched" mark. Returns list of
    (task_id, chosen_source, decision_hash, dispatch_id).

    war-001-recovery: crash-idempotent. If a previous drain died between
    create_dispatch() and the dispatched mark, the dispatch record exists
    while the task is still "claimed" (pre-INX-010: "queued"). The next
    drain completes such rows from the open dispatch instead of minting
    a duplicate — a task is never double-dispatched by recovery. A row
    claimed with NO open dispatch is left alone: its owner may still be
    governing, and there is no lease expiry to distinguish that from a
    crash before create_dispatch().

    INX-010: before governing, each candidate row is taken with
    the CAS claim above (org-030 ref-lease-queue semantics). A
    drain that loses the claim race skips the row — concurrent
    drains can no longer double-dispatch one queued item. If
    governing/dispatch raises in-process and no dispatch was
    created, the claim is released back to "queued" before the
    exception propagates, so a transient failure cannot strand
    the row in "claimed" forever.
    """
    import governor as G
    import dispatch as D
    import recovery as R
    claimant = f"drain-{os.getpid()}-{threading.get_ident()}"
    # Recovery completion: claimed rows that already have an open
    # dispatch (owner died after create_dispatch) are finished here.
    open_dispatch_ids = set()
    for rec in _load():
        if rec.get("status") == "claimed":
            open_id = R.open_dispatch_for(rec["task_id"])
            if open_id is not None:
                open_dispatch_ids.add(rec["task_id"])
                # Fenced by the claim generation we read; a row
                # reaped/re-claimed since the scan refuses (the new
                # owner / next recovery pass completes it instead).
                _locked_update(rec["task_id"], "claimed",
                               rec.get("claimed_by"),
                               expected_version=int(
                                   rec.get("version", 0)),
                               status="dispatched",
                               dispatch_id=open_id,
                               allow_expired_lease=True)
    reap_expired(exclude_task_ids=open_dispatch_ids)
    done = []
    for rec in pending()[:limit]:
        version = claim(rec["task_id"], claimant,
                        ttl_seconds=claim_ttl_seconds)
        if version is None:
            continue  # CAS lost: another drain owns this row now.
        dispatch_id = ""
        fenced = False
        try:
            # Govern is unbounded vs the claim TTL: heartbeat renews
            # the lease while it runs (WAVE6 production renew caller).
            with _claim_heartbeat(rec["task_id"], claimant, version,
                                  claim_ttl_seconds,
                                  heartbeat_interval_seconds) as hb:
                g = G.govern(to_features(rec), proposer="queue")
            d = g["decision"]
            receipt = g.get("receipt", {}) or {}
            # Final fence before any effect: if the lease was lost
            # (heartbeat refused) or a last renew fails, another
            # owner may hold the row — create nothing, mark nothing.
            if hb["lost"] or not renew_claim(
                    rec["task_id"], claimant, version,
                    ttl_seconds=claim_ttl_seconds):
                done.append({"task_id": rec["task_id"], "chosen": "",
                             "strategy": getattr(d, "strategy", ""),
                             "reason": "fenced: claim lease lost "
                                       "during govern; no dispatch "
                                       "created",
                             "dispatch_id": ""})
                continue
            if d.chosen_source:
                # Atomic check-and-create under the dispatches lock:
                # no window where a concurrent drain/recovery also
                # sees "no open dispatch" and mints a duplicate.
                dispatch_id, _created = D.create_dispatch_if_no_open(
                    d,
                    task_id=rec["task_id"],
                    expected_artifact=rec.get("required_artifact", ""),
                    deadline_seconds=deadline_seconds,
                    source=d.chosen_source,
                    decision_hash=receipt.get("decision_hash", ""))
                # Status + dispatch_id + decision_hash in one locked
                # write. Checked: if fenced out, the dispatch still
                # exists and recovery completion finishes the row —
                # report that honestly instead of claiming success.
                if not _locked_update(
                        rec["task_id"], "claimed", claimant,
                        expected_version=version,
                        status="dispatched", dispatch_id=dispatch_id,
                        decision_hash=receipt.get("decision_hash", "")):
                    fenced = True
            else:
                if not _locked_update(rec["task_id"], "claimed",
                                      claimant,
                                      expected_version=version,
                                      status="blocked"):
                    fenced = True
                dispatch_id = ""
        except BaseException:
            # Release the claim unless a dispatch already exists —
            # that row is completed by the recovery scan above.
            try:
                has_dispatch = R.open_dispatch_for(
                    rec["task_id"]) is not None
            except Exception:
                has_dispatch = True  # unknown: do not risk re-dispatch
            if not has_dispatch:
                # Checked release: False = row already reaped/
                # re-claimed; the new owner governs its fate.
                _locked_update(rec["task_id"], "claimed", claimant,
                               expected_version=version,
                               status="queued", claimed_by="",
                               claimed_at=None, lease_expires_at=None)
            raise
        done.append({"task_id": rec["task_id"],
                     "chosen": d.chosen_source,
                     "strategy": d.strategy,
                     "reason": (("fenced: row update refused; "
                                 "recovery completes from open "
                                 "dispatch. " if fenced else "")
                                + d.reason[:120]),
                     "dispatch_id": dispatch_id})
    return done
