"""Tamper-evident falsification log (HIGH J-020 2026-10-10).

The falsification log (~/workspace/compute/falsification.jsonl) records every
proven defect found by dogfood tracks and red-team waves. J-020 demonstrated
it was forgeable: no hash chain, no signatures, no readers -- a forged
backdated entry and an in-place severity edit were both undetectable.

This module makes the log tamper-evident:

  - Every appended entry carries ``prev_hash`` (the previous entry's
    ``entry_hash``) and ``entry_hash`` (sha256 over the canonical entry
    body). Altering any entry breaks every later link.
  - The 171 legacy entries (written before chaining existed) are NOT
    rewritten -- history is append-only. Instead, the first chained entry
    anchors them: its ``prev_hash`` is ``GENESIS:<sha256 of all preceding
    raw bytes>``. Tampering with a legacy line breaks the anchor.
  - The witness (falsification.witness.json) pins ``legacy_prefix_sha256``:
    the hash of the pre-chain prefix as established against the GENESIS
    anchor. A forged legacy prefix + re-chain through this module updates
    the head and recomputes the anchor but cannot move the pin, so
    verify() reports the forgery. Honest boundary: an actor who rewrites
    BOTH the log and the witness out-of-band forges consistently; true
    independence needs an external append-only store (the ledger).
  - ``verify()`` walks the file and reports every break with line numbers.
  - Appends take an exclusive flock, so concurrent lanes cannot interleave
    partial lines.

RIGOR R-3 (2026-10-10): the witness and the proof-ledger anchor live on
the same VM as the writer, so they are tripwires, not tamper evidence.
The out-of-band head (``seq`` + ``entry_hash`` + ``legacy_prefix_sha256``)
is copied to ``~/workspace/dogfood/audit/oob-heads/compute.json`` -- a
store this module never writes to -- by the parent agent only. Until
that copy exists and is refreshed, nothing here may be called
tamper-evident; same-VM limitation documented in AUDIT-APPLICATION.md.
A missing or stale out-of-band checkpoint downgrades integrity claims
to UNKNOWN, never PROVEN.

CLI:
    python3 -m pipeline.falsification verify [--path P]
    python3 -m pipeline.falsification append --entry-file E.json [--path P]

Convention for lanes: append via this module, never by raw ``>>``.

SHORT CLAIM-IDS (v2, 2026-10-11, brutal-audit round 4 lane D --
structural fix for the secret-scrub long-identifier trap):
  Old free-form claim slugs (``bypass/F-RT3-airgap-index-permutation-
  2026-10-10`` and friends, 40-49 chars) kept tripping the scrubber's
  LONG_PAT + entropy heuristic, forcing lanes to pile exact-slug
  entries into ``.secrets-allowlist``. New claims minted through this
  module MUST use the short format produced by mint_claim_id():
      c<seq>-<8 lowercase hex>      e.g.  c266-3eb9406f
  Grammar: literal ``c``, one or more decimal digits (the entry's
  ``seq``), one hyphen, exactly 8 hex chars. Total length <= 16 --
  can never reach LONG_PAT's 32-char floor, so it can never trip the
  gate no matter its entropy. The scrubber carries a narrow
  ``c<seq>-<hex8>`` shape exemption (bin/secret-scrub.py and
  rust-audit/rs/src/bin/secret-scrub-rs.rs) -- LONG_PAT itself is
  untouched. Existing long slugs in falsification.jsonl are
  GRANDFATHERED: the log is append-only, history is never rewritten,
  their exact-slug allowlist entries stay until nothing references
  them again.
"""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    # Package import path (production: python3 -m pipeline.falsification).
    from pipeline import rigor_policy as _rigor_policy
except ImportError:
    # Bare-module import path (tests: sys.path includes pipeline/ itself).
    import rigor_policy as _rigor_policy  # type: ignore[no-redef]

SCHEMA = "falsification-entry/1"
#: Witness schema v2 adds ``legacy_prefix_sha256`` (HIGH GENESIS-forgery
#: 2026-10-10): the v1 witness published only the chain head, so a
#: forged "legacy-format" prefix + re-chain via this module verified
#: clean -- the GENESIS anchor bound whatever bytes were present at
#: re-chain time and verify() held no independent record of the
#: original 171 legacy entries. The witness now pins the legitimate
#: legacy-prefix hash; any prefix mutation fails verify.
WITNESS_SCHEMA = "falsification-witness/2"
#: Entry schema (RIGOR R-9, R-1, R-4): the single schema authority is
#: rigor_policy.yaml, enforced by pipeline/rigor_policy.py
#: (validate_entry) at the top of append() -- fail-closed. CONVERGENCE
#: (2026-10-10): an earlier revision of this file carried a parallel
#: freeze (VERDICT_ENUM with legacy spellings FIXED/OPEN/...); it was
#: removed in favor of the policy's canonical spellings because two
#: competing frozen schemas are exactly the drift R-9 forbids.
#: Canonical mappings for readers of legacy prose statuses:
#:   FIXED prose      -> kind=fix-claim + scope + evidence refs (or
#:                       work_status=DONE for work completion)
#:   OPEN             -> work_status=QUEUED/IN_FLIGHT or
#:                       evidence_verdict=UNKNOWN, per meaning
#:   SUPERSEDED-BY-BYPASS -> kind=claim-supersede with
#:                       supersedes_claim_id + defeating_probe_ref
#:   WONT-FIX         -> kind=triage with decision=wont-fix +
#:                       wont_fix_reason + complexity_budget (R-4)
#:   instance-only    -> scope=INSTANCE_ONLY (default for fix claims)
#:   class-verified   -> scope=CLASS, requires all four
#:                       class_closure_requires gates (R-1)
#: Legacy entries are grandfathered: the gate runs on new appends
#: only, never on reads or history (no rewrite API exists).
DEFAULT_PATH = Path(__file__).resolve().parent.parent / "falsification.jsonl"
#: The witness publishes the chain head (seq + entry_hash) to a separate
#: file. MEDIUM J-020-residual (wave7 2026-10-10): verify() compared only
#: against the file's own contents, so tail truncation and full rewrite
#: (recomputing the chain via this module) both verified clean. The
#: witness defeats out-of-band edits (raw >>, editor truncations) that
#: never update it. Honest boundary: an actor with write access to BOTH
#: files who rewrites via this module still forges consistently -- true
#: independence needs an external append-only system (the ledger).
DEFAULT_WITNESS_PATH = Path(__file__).resolve().parent.parent / \
    "falsification.witness.json"

#: External anchoring (HIGH GENESIS-pin-bypass 2026-10-10, wave11).
#: The witness pin was bypassed by the exact attack it was built to stop:
#: re-chain the forged log (0.08s), the GENESIS anchor matches the forged
#: prefix, ``pin-legacy`` returns rc=0 and pins the forgery. The pin's
#: security reduced entirely to witness-file integrity, which has no
#: protection beyond the log's. Pattern across waves 9-11: trust anchors
#: built inside the trust domain they anchor. The fix moves the anchor
#: OUTSIDE the writer's write domain: the proof-ledger
#: (~/workspace/proof-ledger/ledger.jsonl) is append-only, hash-chained,
#: and independently auditable (``pl audit``) by parties other than the
#: pipeline. The legacy pin is published there under a well-known claim
#: id with FIRST-WRITE-WINS semantics: the earliest pin assertion is
#: authoritative, so an attacker who rewrites log + witness cannot move
#: the anchor without rewriting the shared ledger chain (detectable by
#: any independent ``pl audit``) or publishing a visibly conflicting
#: second pin (itself tamper evidence). Honest boundary: an attacker
#: with full VM write access who rewrites the ledger chain too forges
#: consistently -- but that attack breaks the chain for every other
#: ledger consumer, unlike the silent single-file rewrite.
LEDGER_PIN_CLAIM_ID = "falsification-legacy-pin"
LEDGER_HEAD_CLAIM_ID = "falsification-chain-head"
#: (Retired wave15 2026-10-10: PL_BIN was __file__-derived, so a copied
#: module looked for the pl binary in the wrong place. _pl_bin()
#: prefers the module-relative path and falls back to the canonical
#: home-relative path.)


def _pl_ledger_path(ledger_path: str | Path | None = None) -> Path:
    """Resolve the proof-ledger path: explicit arg, PL_LEDGER env, default."""
    if ledger_path is not None:
        return Path(ledger_path)
    env = os.environ.get("PL_LEDGER")
    if env:
        return Path(env)
    return Path.home() / "workspace" / "proof-ledger" / "ledger.jsonl"


def _run_pl(*argv: str, ledger_path: str | Path | None = None,
            timeout: int = 30) -> tuple[int | None, str, str]:
    """Run the pl binary. Returns (rc, stdout, stderr); rc None if missing."""
    env = dict(os.environ)
    env["PL_LEDGER"] = str(_pl_ledger_path(ledger_path))
    pl_bin = _pl_bin()
    try:
        proc = subprocess.run([str(pl_bin), *argv], env=env,
                              capture_output=True, text=True, timeout=timeout)
    except FileNotFoundError:
        return None, "", f"pl binary missing: {pl_bin}"
    except subprocess.TimeoutExpired:
        return None, "", "pl timed out"
    return proc.returncode, proc.stdout, proc.stderr


def _ledger_records(ledger_path: str | Path | None = None) -> list[dict]:
    """Parse the proof-ledger JSONL into record dicts (skips bad lines)."""
    lp = _pl_ledger_path(ledger_path)
    if not lp.exists():
        return []
    out = []
    try:
        for ln in lp.read_text(encoding="utf-8").split("\n"):
            ln = ln.strip()
            if not ln:
                continue
            try:
                obj = json.loads(ln)
            except json.JSONDecodeError:
                continue
            if isinstance(obj, dict):
                out.append(obj)
    except OSError:
        return []
    return out


def _parse_evidence_pin(evidence: object) -> str | None:
    """Extract legacy_prefix_sha256=<64hex> from a pl evidence string."""
    if not isinstance(evidence, str):
        return None
    for token in evidence.split():
        if token.startswith("legacy_prefix_sha256="):
            pin = token.split("=", 1)[1]
            if len(pin) == 64 and all(c in "0123456789abcdef" for c in pin):
                return pin
    return None


def read_ledger_pins(ledger_path: str | Path | None = None
                     ) -> list[tuple[str, str]]:
    """All (pin, recorded_at) published under the legacy-pin claim, in order.

    First-write-wins: the EARLIEST assertion is authoritative. A second pin
    assertion is not an update -- it is conflicting-anchor tamper evidence.
    """
    pins = []
    for rec in _ledger_records(ledger_path):
        if rec.get("kind") != "assertion":
            continue
        if rec.get("claim_id") != LEDGER_PIN_CLAIM_ID:
            continue
        pin = _parse_evidence_pin(rec.get("evidence"))
        if pin:
            pins.append((pin, str(rec.get("recorded_at", ""))))
    return pins


def read_ledger_heads(ledger_path: str | Path | None = None
                      ) -> list[tuple[int, str, str]]:
    """All (seq, head_hash, recorded_at) under the chain-head claim, in order.

    Latest-wins for heads (they advance). Unlike pins, multiple head
    assertions are normal -- publish-head runs periodically.
    """
    heads = []
    for rec in _ledger_records(ledger_path):
        if rec.get("kind") != "assertion":
            continue
        if rec.get("claim_id") != LEDGER_HEAD_CLAIM_ID:
            continue
        ev = rec.get("evidence")
        if not isinstance(ev, str):
            continue
        seq = hsh = None
        for token in ev.split():
            if token.startswith("seq="):
                try:
                    seq = int(token.split("=", 1)[1])
                except ValueError:
                    seq = None
            elif token.startswith("head_hash="):
                hsh = token.split("=", 1)[1]
        if isinstance(seq, int) and isinstance(hsh, str) and len(hsh) == 64:
            heads.append((seq, hsh, str(rec.get("recorded_at", ""))))
    return heads


def _read_pin_claim(ledger_path: str | Path | None = None
                  ) -> tuple[str, str] | None:
    """The legacy pin from the CLAIM record's text, if it carries one.

    LOW ledger-layer pin uniqueness (wave15 2026-10-10): first-write-
    wins was enforced only in this Python helper -- ``pl assert``
    accepts unlimited distinct assertions on the same claim_id, so a
    direct assert of a distinct pin (or a first-publisher-wins race on
    a fresh ledger) bypassed the helper. The proof-ledger DOES enforce
    first-write-wins at the ledger layer for CLAIM text: ``pl claim``
    refuses a different text for an existing id (rc=4) and treats an
    identical re-publish as a no-op. So the authoritative pin now
    lives in the claim text (``legacy_prefix_sha256=<64hex>``); the
    assertion evidence is the legacy location (kept for backward
    compatibility with pins published before this change).
    Returns (pin, recorded_at) or None.
    """
    for rec in _ledger_records(ledger_path):
        if rec.get("kind") != "claim":
            continue
        if rec.get("id") != LEDGER_PIN_CLAIM_ID:
            continue
        pin = _parse_evidence_pin(rec.get("text"))
        if pin:
            return pin, str(rec.get("recorded_at", ""))
        return None
    return None


def publish_pin_to_ledger(pin: str, seq: int | None,
                          ledger_path: str | Path | None = None
                          ) -> tuple[bool, str]:
    """Publish the legacy-prefix pin to the proof-ledger (first-write-wins).

    The pin is published in the CLAIM text (ledger-layer first-write-
    wins: ``pl claim`` refuses a different text for an existing id),
    then as an assertion (legacy location, kept for backward
    compatibility). Refuses when a DIFFERING pin is already published:
    the earliest pin is authoritative and a second pin is
    conflicting-anchor tamper evidence, never an update.
    Re-publishing the IDENTICAL pin is a no-op (LOW pin-publish race,
    wave13 2026-10-10: the old check-then-act refused even identical
    re-publishes, so a publisher that crashed between assert and ack
    could never retry -- permanent CONFLICT, a fail-closed DoS on
    verification).

    Trusted-setup ceremony (wave15): on a FRESH ledger the operator
    must publish the honest pin (``pin-legacy``) BEFORE any pipeline
    use -- whoever publishes first wins, at the ledger layer, not
    just in this helper. If a pin is already published that the
    operator did not publish, the ledger is compromised: do not use
    it, investigate.
    """
    if len(pin) != 64:
        return False, "pin must be 64 hex chars"
    claim_pin = _read_pin_claim(ledger_path)
    existing = read_ledger_pins(ledger_path)
    authoritative = (claim_pin[0] if claim_pin
                     else existing[0][0] if existing else None)
    if authoritative:
        at = (claim_pin[1] if claim_pin else existing[0][1])
        if authoritative == pin:
            return True, (f"ledger pin already published at {at} "
                          f"(identical pin -- no-op, not a conflict)")
        return False, (f"REFUSED: ledger pin already published at {at} "
                       f"(first-write-wins); a second pin would be "
                       f"conflicting-anchor tamper evidence")
    rc, out, err = _run_pl("claim", f"id={LEDGER_PIN_CLAIM_ID}",
                           "kind=falsification-pin",
                           f"text=legacy_prefix_sha256={pin}",
                           ledger_path=ledger_path)
    if rc is None:
        return False, f"pl unavailable: {err}"
    if rc != 0 and "already recorded" not in (out + err):
        return False, f"pl claim failed rc={rc}: {(out + err).strip()[:200]}"
    ev = f"legacy_prefix_sha256={pin}"
    if seq is not None:
        ev += f" pinned_at_seq={seq}"
    rc, out, err = _run_pl("assert", f"id={LEDGER_PIN_CLAIM_ID}",
                           "state=proven", f"evidence={ev}",
                           ledger_path=ledger_path)
    if rc != 0:
        return False, f"pl assert failed rc={rc}: {(out + err).strip()[:200]}"
    return True, f"ledger pin published: {pin[:12]}..."


def publish_head_to_ledger(seq: int, head_hash: str,
                           ledger_path: str | Path | None = None
                           ) -> tuple[bool, str]:
    """Publish the current chain head to the proof-ledger (latest-wins).

    A tripwire for the incompetent variant: an attacker who rewrites the
    log but does not publish a new head is caught by the ledger/head
    comparison in verify(). A knowledgeable attacker who also publishes
    a head leaves a visible assertion in the shared ledger -- unlike the
    silent witness rewrite. Documented boundary, not a strong anchor;
    the pin (first-write-wins) is the strong one.
    """
    if len(head_hash) != 64:
        return False, "head_hash must be 64 hex chars"
    rc, out, err = _run_pl("claim", f"id={LEDGER_HEAD_CLAIM_ID}",
                           "kind=falsification-head", ledger_path=ledger_path)
    if rc is None:
        return False, f"pl unavailable: {err}"
    if rc != 0 and "already recorded" not in (out + err):
        return False, f"pl claim failed rc={rc}: {(out + err).strip()[:200]}"
    rc, out, err = _run_pl("assert", f"id={LEDGER_HEAD_CLAIM_ID}",
                           "state=proven",
                           f"evidence=seq={seq} head_hash={head_hash}",
                           ledger_path=ledger_path)
    if rc != 0:
        return False, f"pl assert failed rc={rc}: {(out + err).strip()[:200]}"
    return True, f"ledger head published: seq={seq} {head_hash[:12]}..."


def ledger_chain_ok(ledger_path: str | Path | None = None) -> bool:
    """Check the proof-ledger's own chain integrity via ``pl audit``."""
    rc, _out, _err = _run_pl("audit", ledger_path=ledger_path, timeout=60)
    return rc == 0


def _canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _entry_hash(prev_hash: str, seq: int, chained_at: str, entry: dict) -> str:
    body = {"schema": SCHEMA, "seq": seq, "prev_hash": prev_hash,
            "chained_at": chained_at, "entry": entry}
    return _sha256_hex(_canonical(body))


# Short claim-id grammar: ``c<seq>-<8 hex>`` (see module docstring).
# The shape is deliberately narrow: a bare ``c123`` prefix or a
# truncated/long hex tail does NOT match, so it cannot be used to
# mask credential material.
_CLAIM_ID_RE = re.compile(r"^c\d+-[0-9a-f]{8}$")


def mint_claim_id(seq: int, rand8: str | None = None) -> str:
    """Mint a short v2 claim id: ``c<seq>-<8 hex>`` (max ~16 chars).

    ``seq`` is the entry's 1-based line number in falsification.jsonl
    (``len(lines) + 1`` as computed inside append()). The 8-hex tail is
    the first 8 chars of sha256(``"<seq>:<utc-now>:<16 rand bytes>"``)
    unless ``rand8`` is supplied (tests). The id is human-sortable by
    seq, globally unambiguous within the log, and -- by construction
    under LONG_PAT's 32-char floor -- can never trip the secret
    gate. All new claim_ids MUST be minted here; never hand-write a
    long descriptive slug.
    """
    if not isinstance(seq, int) or seq < 1:
        raise ValueError(f"mint_claim_id: seq must be a positive int, got {seq!r}")
    if rand8 is None:
        tail = _sha256_hex(
            f"{seq}:{_utc_iso()}:{os.urandom(16).hex()}".encode()
        )[:8]
    else:
        if not re.fullmatch(r"[0-9a-f]{8}", rand8):
            raise ValueError(f"mint_claim_id: rand8 must be 8 hex chars, got {rand8!r}")
        tail = rand8
    cid = f"c{seq}-{tail}"
    assert _CLAIM_ID_RE.fullmatch(cid), cid  # grammar holds by construction
    return cid


def _is_chained(obj: dict) -> bool:
    return isinstance(obj, dict) and "entry_hash" in obj


def _legacy_prefix(raw: str) -> tuple[bytes, dict | None]:
    """Split raw log text into (legacy_bytes, first_chained_obj).

    legacy_bytes are the exact bytes preceding the first chained entry
    (the GENESIS anchor domain). first_chained_obj is None when the log
    has no chained entries yet.
    """
    legacy = b""
    first = None
    for ln in raw.split("\n"):
        if not ln.strip():
            continue
        try:
            obj = json.loads(ln)
        except json.JSONDecodeError:
            continue
        if _is_chained(obj):
            first = obj
            break
        legacy += (ln + "\n").encode("utf-8")
    return legacy, first


def _establish_pin(raw: str, witness_path: str | Path) -> str | None:
    """Return the legacy-prefix pin to publish, or None.

    Carries forward an existing pin from the witness file. Otherwise
    establishes it from the current log state -- but ONLY when the
    current legacy prefix matches the GENESIS anchor of the first
    chained entry (or the log has no chained entries yet, in which
    case the whole current content is the prefix). A prefix that does
    not match its anchor is already a verify() violation; pinning it
    would bless a forgery, so no pin is established then.
    """
    wp = Path(witness_path)
    if wp.exists():
        try:
            w = json.loads(wp.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            w = {}
        pin = w.get("legacy_prefix_sha256")
        if isinstance(pin, str) and pin:
            return pin
    legacy, first = _legacy_prefix(raw)
    digest = _sha256_hex(legacy)
    if first is None:
        return digest
    if first.get("prev_hash") == "GENESIS:" + digest:
        return digest
    return None


def append(path: str | Path, fields: dict,
           witness_path: str | Path | None = None) -> dict:
    """Append a falsification entry, hash-chained. Returns the sealed line.

    ``fields`` is the entry payload (claim_id, severity, evidence, ...).
    Schema authority is rigor_policy.yaml, enforced fail-closed by
    pipeline/rigor_policy.py (validate_entry) before sealing: typed
    evidence_verdict/work_status only (RIGOR R-9); fix claims via
    kind=fix-claim with scope defaulting to INSTANCE_ONLY (RIGOR R-1);
    bypasses via kind=claim-supersede linked to the defeating probe;
    no detector without consumer + enforcement policy (RIGOR R-6).
    Violations raise RigorPolicyViolation (a ValueError subclass) --
    never silently accepted. Historical entries are grandfathered: the
    gate runs on new appends only, never on reads or rewrites (there
    is no rewrite API).
    The chain head (seq + entry_hash) is published to the witness file
    (sibling ``falsification.witness.json`` by default) under its own
    lock, so out-of-band edits to the log are detectable by verify().
    Raises ValueError on non-JSON-able fields, OSError on I/O failure.
    """
    p = Path(path)
    wp = Path(witness_path) if witness_path is not None \
        else DEFAULT_WITNESS_PATH
    # Rigor policy gate (rigor_policy.yaml): fail-closed schema/contract
    # check on every new entry. Returns a normalized copy (scope
    # defaulted); raises RigorPolicyViolation on violation.
    fields = _rigor_policy.validate_entry(fields)
    try:
        _canonical(fields)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"falsification append: fields not JSON-canonical: {exc}")
    sealed: dict = {}
    with open(p, "a+", encoding="utf-8") as fh:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        try:
            fh.seek(0)
            raw = fh.read()
            lines = [ln for ln in raw.split("\n") if ln.strip()]
            prev_hash = None
            for ln in reversed(lines):
                try:
                    obj = json.loads(ln)
                except json.JSONDecodeError:
                    continue
                if _is_chained(obj):
                    prev_hash = obj["entry_hash"]
                    break
            if prev_hash is None:
                # First chained entry: anchor all preceding raw bytes
                # (legacy pre-chain entries). Tampering with them later
                # breaks this anchor.
                prev_hash = "GENESIS:" + _sha256_hex(raw.encode("utf-8"))
            seq = len(lines) + 1
            chained_at = _utc_iso()
            entry_hash = _entry_hash(prev_hash, seq, chained_at, fields)
            sealed = {"schema": SCHEMA, "seq": seq, "prev_hash": prev_hash,
                      "chained_at": chained_at, "entry": fields,
                      "entry_hash": entry_hash}
            fh.seek(0, 2)
            fh.write(json.dumps(sealed, sort_keys=True, ensure_ascii=False)
                     + "\n")
            fh.flush()
            os.fsync(fh.fileno())
            # Publish the chain head to the witness file while still
            # holding the log lock: two concurrent appends cannot invert
            # witness/log order. A crash between the two leaves the
            # witness behind the log, which verify() treats as
            # stale-but-consistent, never as a break. HIGH GENESIS-forgery
            # (2026-10-10): the witness also pins the legacy-prefix hash.
            # The pin is carried forward once established, never
            # recomputed from current bytes -- a forged prefix + re-chain
            # through this module updates the head but cannot move the
            # pin. Honest boundary: an actor who rewrites BOTH the log
            # and the witness out-of-band forges consistently; true
            # independence needs an external append-only store.
            pin = _establish_pin(raw, wp)
            witness = {"schema": WITNESS_SCHEMA, "seq": seq,
                       "entry_hash": entry_hash, "chained_at": chained_at,
                       "log": str(p),
                       "legacy_prefix_sha256": pin}
            wp.parent.mkdir(parents=True, exist_ok=True)
            with open(wp, "w", encoding="utf-8") as wf:
                fcntl.flock(wf.fileno(), fcntl.LOCK_EX)
                try:
                    wf.write(json.dumps(witness, sort_keys=True,
                                        ensure_ascii=False) + "\n")
                    wf.flush()
                    os.fsync(wf.fileno())
                finally:
                    fcntl.flock(wf.fileno(), fcntl.LOCK_UN)
        finally:
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
    return sealed


def verify(path: str | Path,
           witness_path: str | Path | None = None,
           check_ledger: bool = True,
           anchor_report: list | None = None) -> list[str]:
    """Verify the hash chain. Returns violations (empty = valid).

    anchor_report (optional list): when the ledger anchor is skipped
    because it does not apply to this log, a note is appended here
    (and always printed to stderr) -- the skip is never silent, and a
    caller that seals verification outcomes can seal the note with
    them. "Verify clean" must never imply the anchor was consulted.

    When a witness file is given (or the default sibling exists), the
    published chain head is compared against the log tail: truncation
    or out-of-band rewrite that the in-file chain cannot see is
    reported as a witness mismatch. A missing witness is not a
    violation (fresh setups); a stale witness (behind the log, e.g.
    crash between writes) is not a violation either -- only a witness
    AHEAD of or DIVERGING from the log tail breaks.

    External anchoring (HIGH GENESIS-pin-bypass 2026-10-10, wave11;
    HIGH ledger-deletion fail-open 2026-10-10, wave13): when
    check_ledger is true (default), the proof-ledger is consulted for
    the legacy-pin claim. The EARLIEST pin assertion is authoritative
    (first-write-wins); a second DISTINCT pin is conflicting tamper
    evidence (identical re-publishes are a no-op, not a conflict). A
    log whose legacy prefix disagrees with the ledger pin is forged.
    A MISSING pin is a ``ledger_anchor_missing`` violation, never a
    silent skip: the anchor applies to the production log path or when
    PL_LEDGER is explicitly set, and in both cases "never published"
    and "ledger deleted" are indistinguishable and equally
    unverifiable -- an absent anchor is as loud as a mismatched one
    (fail-closed). Fresh setups must run ``pin-legacy`` before verify
    is meaningful. When the anchor does not apply to the log at all
    (scratch log with PL_LEDGER unset), the skip is LOUD: a stderr
    warning plus an entry in ``anchor_report`` when provided -- never
    a silent skip (wave15).
    """
    p = Path(path)
    violations: list[str] = []
    if not p.exists():
        return [f"missing log file: {p}"]
    raw_lines = p.read_text(encoding="utf-8").split("\n")
    # Drop the trailing empty string from a final newline, keep interior
    # blanks as parse violations.
    if raw_lines and raw_lines[-1] == "":
        raw_lines.pop()
    legacy_bytes = b""
    saw_chained = False
    expected_prev: str | None = None
    tail_seq: int | None = None
    tail_hash: str | None = None
    for idx, ln in enumerate(raw_lines, start=1):
        if not ln.strip():
            violations.append(f"line {idx}: blank line in log")
            continue
        try:
            obj = json.loads(ln)
        except json.JSONDecodeError as exc:
            violations.append(f"line {idx}: invalid JSON ({exc})")
            continue
        if not _is_chained(obj):
            if saw_chained:
                violations.append(
                    f"line {idx}: unchained entry after chained entries "
                    f"(chain broken by raw append)")
            else:
                legacy_bytes += (ln + "\n").encode("utf-8")
            continue
        # Chained entry: verify linkage then content hash.
        saw_chained = True
        prev_hash = obj.get("prev_hash")
        if expected_prev is None:
            # First chained entry: prev must anchor the legacy prefix.
            anchor = "GENESIS:" + _sha256_hex(legacy_bytes)
            if prev_hash != anchor:
                violations.append(
                    f"line {idx}: legacy anchor mismatch -- entries before "
                    f"the chain were modified (or the anchor is forged)")
        elif prev_hash != expected_prev:
            violations.append(
                f"line {idx}: prev_hash mismatch -- chain link broken "
                f"(entry replaced or reordered)")
        body_hash = _entry_hash(obj.get("prev_hash", ""), obj.get("seq", 0),
                                obj.get("chained_at", ""), obj.get("entry", {}))
        if body_hash != obj.get("entry_hash"):
            violations.append(
                f"line {idx}: entry_hash mismatch -- entry content was "
                f"altered after sealing")
        expected_prev = obj.get("entry_hash")
        tail_seq = obj.get("seq")
        tail_hash = obj.get("entry_hash")
    # Witness check: the published chain head must match the log tail.
    wp = Path(witness_path) if witness_path is not None \
        else DEFAULT_WITNESS_PATH
    if wp.exists() and tail_seq is not None:
        try:
            w = json.loads(wp.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            violations.append(f"witness unreadable: {wp} ({exc})")
            return violations
        w_seq = w.get("seq")
        w_hash = w.get("entry_hash")
        if w.get("schema") not in (WITNESS_SCHEMA, "falsification-witness/1"):
            violations.append(f"witness schema mismatch: {wp}")
        # HIGH GENESIS-forgery (2026-10-10): the pinned legacy-prefix
        # hash is independent of the re-chainable GENESIS anchor. A
        # forged legacy prefix + re-chain updates the head and the
        # anchor but cannot move the pin.
        pin = w.get("legacy_prefix_sha256")
        if isinstance(pin, str) and pin:
            if _sha256_hex(legacy_bytes) != pin:
                violations.append(
                    "legacy prefix mismatch: pre-chain history was "
                    "modified after the pin was established (GENESIS "
                    "forgery) -- the chained anchor alone cannot "
                    "distinguish the original 171 legacy entries from "
                    "forged ones")
        if w_seq == tail_seq and w_hash != tail_hash:
            violations.append(
                f"witness mismatch: published head seq={w_seq} hash "
                f"{str(w_hash)[:12]}... != log tail hash "
                f"{str(tail_hash)[:12]}... -- tail entry rewritten "
                f"out-of-band")
        elif isinstance(w_seq, int) and isinstance(tail_seq, int) \
                and w_seq > tail_seq:
            violations.append(
                f"witness mismatch: published head seq={w_seq} is ahead "
                f"of log tail seq={tail_seq} -- log truncated")
        # w_seq < tail_seq: stale witness (crash between writes); the
        # log itself verifies, so this is not a violation.
    if check_ledger:
        if _ledger_applies_to(path):
            violations.extend(_verify_ledger_anchor(legacy_bytes, tail_seq,
                                                    tail_hash))
        else:
            # LOW silent-skip (wave15 2026-10-10): the anchor decision
            # is never silent. A scratch log legitimately has a
            # different legacy prefix, so the production pin must not
            # be consulted for it -- but "verify clean" must never
            # imply the anchor was checked. Warn on stderr and record
            # the skip for programmatic callers via anchor_report.
            note = (
                f"ledger anchor not applicable to {p}: not the canonical "
                f"production log ({_canonical_production_log()}) and "
                f"PL_LEDGER unset -- pre-chain history checked against "
                f"the in-file GENESIS anchor only")
            print(f"warning: falsification.verify: {note}", file=sys.stderr)
            if anchor_report is not None:
                anchor_report.append(note)
    return violations


def _canonical_production_log() -> Path:
    """Canonical identity of the production falsification log.

    LOW verifier-location dependence (wave15 2026-10-10): the old
    _ledger_applies_to compared the log path against DEFAULT_PATH,
    which is derived from __file__ -- a copy of this module in /tmp
    (routine red-team practice) computed a different default, so the
    ledger anchor was silently skipped when verifying the production
    log and "verify clean" gave no indication the anchor was never
    consulted. The anchor decision is about the LOG's identity, not
    the verifier's location: the canonical production log path is
    home-relative and independent of where this module was imported
    from. (The operational DEFAULT_PATH stays __file__-derived; only
    the anchor-applicability decision uses the canonical identity.)
    """
    return Path.home() / "workspace" / "compute" / "falsification.jsonl"


def _pl_bin() -> Path:
    """Locate the pl binary, independent of verifier location.

    The module-relative path is preferred (relocated trees keep
    working); the canonical home-relative path is the fallback so a
    copied module (e.g. /tmp) can still reach the real ledger
    tooling instead of failing closed on a missing binary.
    """
    by_file = (Path(__file__).resolve().parent.parent.parent
               / "proof-ledger" / "pl")
    if by_file.exists():
        return by_file
    return Path.home() / "workspace" / "proof-ledger" / "pl"


def _ledger_applies_to(path: str | Path) -> bool:
    """Whether the proof-ledger anchor applies to this log path.

    The ledger pin anchors THE production falsification log's legacy
    prefix -- a scratch log legitimately has a different prefix, so
    consulting the production pin for it would be a false positive by
    design. The anchor applies when the log IS the canonical
    production log (resolved absolute path comparison -- never the
    verifier's location), or when PL_LEDGER is explicitly set
    (explicit operator intent: tests and operators verifying a
    specific log against a specific ledger).
    """
    if "PL_LEDGER" in os.environ:
        return True
    try:
        return (Path(path).resolve()
                == _canonical_production_log().resolve())
    except OSError:
        return False


def _verify_ledger_anchor(legacy_bytes: bytes, tail_seq: int | None,
                          tail_hash: str | None) -> list[str]:
    """Check the log against the proof-ledger external anchor.

    HIGH ledger-deletion fail-open (wave13 2026-10-10): the old code
    silently skipped the pin check when the ledger carried no pin, so
    ``rm ledger.jsonl`` + the 0.08s re-chain forgery verified CLEAN and
    ``pl audit`` reported "OK: 0 records checked". This function now
    fails CLOSED: when the anchor applies to the log being verified, a
    missing pin -- ledger file absent, or present without the pin
    claim -- is a ``ledger_anchor_missing`` violation, never a silent
    skip. An absent anchor is as loud as a mismatched one. Fresh
    setups must run ``pin-legacy`` before verify is meaningful.
    """
    violations: list[str] = []
    pins = read_ledger_pins()
    # LOW ledger-layer pin uniqueness (wave15 2026-10-10): the pin in
    # the CLAIM text is authoritative when present -- pl claim
    # enforces first-write-wins at the ledger layer (a different text
    # for the same id is refused rc=4), while bare assertions are not
    # uniqueness-constrained. Legacy deployments published the pin
    # only in assertion evidence; the earliest assertion is the
    # fallback authority.
    claim_pin = _read_pin_claim()
    # LOW pin-publish race (wave13 2026-10-10): identical re-published
    # pins are redundant, not conflicting -- only DISTINCT pin values
    # are conflicting-anchor tamper evidence. A distinct pin in ANY
    # assertion that disagrees with the authoritative pin is tamper
    # evidence (a direct pl assert bypassing the helper cannot move
    # the anchor, but the attempt is visible).
    distinct: list[tuple[str, str]] = []
    for _pin, _at in pins:
        if _pin not in [d[0] for d in distinct]:
            distinct.append((_pin, _at))
    authoritative = claim_pin[0] if claim_pin else (
        distinct[0][0] if distinct else None)
    auth_at = claim_pin[1] if claim_pin else (
        distinct[0][1] if distinct else "")
    conflicting = [d for d in distinct if d[0] != authoritative]
    if conflicting:
        violations.append(
            f"ledger anchor CONFLICT: {len(distinct)} distinct legacy pins "
            f"published under '{LEDGER_PIN_CLAIM_ID}' (authoritative "
            f"{authoritative[:12] if authoritative else None}... from "
            f"{'claim text' if claim_pin else 'earliest assertion'}, "
            f"conflicting {conflicting[0][1]}) -- conflicting anchors "
            f"are tamper evidence; the authoritative pin "
            f"{authoritative[:12] if authoritative else None}... stands")
        return violations
    if authoritative:
        if not ledger_chain_ok():
            violations.append(
                "proof-ledger chain integrity failure (pl audit != 0) -- "
                "the external anchor is untrustworthy; investigate before "
                "trusting any pin")
            return violations
        if _sha256_hex(legacy_bytes) != authoritative:
            violations.append(
                "legacy prefix mismatch vs LEDGER-published pin "
                f"({authoritative[:12]}... published {auth_at}): "
                "pre-chain history was modified after the external anchor "
                "was established -- the wave-11 GENESIS-pin bypass shape "
                "(forge + re-chain + pin-legacy rc=0) is caught here "
                "because the attacker cannot move the first-written pin")
    else:
        lp = _pl_ledger_path()
        if not lp.exists():
            violations.append(
                f"ledger_anchor_missing: proof-ledger file absent at {lp} "
                "-- the legacy pin cannot be checked; a deleted ledger "
                "must not verify clean (fail-closed: the wave-13 "
                "deletion prelude)")
        else:
            violations.append(
                f"ledger_anchor_missing: no '{LEDGER_PIN_CLAIM_ID}' "
                f"assertion in {lp} -- the legacy pin was never published "
                "or was removed; pre-chain history is unverifiable "
                "(fail-closed)")
    heads = read_ledger_heads()
    if heads and tail_seq is not None and tail_hash:
        h_seq, h_hash, h_at = heads[-1]
        if h_seq == tail_seq and h_hash != tail_hash:
            violations.append(
                f"ledger head mismatch: ledger-published head seq={h_seq} "
                f"hash {h_hash[:12]}... ({h_at}) != log tail hash "
                f"{str(tail_hash)[:12]}... -- tail entry rewritten "
                "out-of-band after the head was anchored")
        elif h_seq > tail_seq:
            violations.append(
                f"ledger head ahead: ledger-published head seq={h_seq} "
                f"({h_at}) > log tail seq={tail_seq} -- log truncated "
                "after the head was anchored")
        # h_seq < tail_seq: stale head (published before later appends);
        # the log itself verifies, so this is not a violation.
    return violations


def _log_tail(path: str | Path) -> tuple[int | None, str | None]:
    """(seq, entry_hash) of the last chained entry, or (None, None)."""
    tail_seq: int | None = None
    tail_hash: str | None = None
    try:
        raw = Path(path).read_text(encoding="utf-8")
    except OSError:
        return None, None
    for ln in raw.split("\n"):
        ln = ln.strip()
        if not ln:
            continue
        try:
            obj = json.loads(ln)
        except json.JSONDecodeError:
            continue
        if _is_chained(obj):
            tail_seq = obj.get("seq")
            tail_hash = obj.get("entry_hash")
    return tail_seq, tail_hash


def _report_integrity_status(path: str | Path, violations: list[str],
                             check_ledger: bool) -> None:
    """Report the policy integrity status (RIGOR R-3).

    A locally-clean chain is not tamper-evident. Per
    rigor_policy.yaml (ledger.require_external_checkpoint), integrity
    status is UNKNOWN when no external chain-head checkpoint exists --
    never PROVEN. Printed to stderr so the "chain OK" stdout contract
    is unchanged. Only meaningful when the ledger anchor applies to
    this log (same scoping as the ledger-anchor check in verify()).
    """
    if not check_ledger or not _ledger_applies_to(path):
        return
    heads = read_ledger_heads()
    checkpoint = None
    if heads:
        h_seq, h_hash, _h_at = heads[-1]
        tail_seq, tail_hash = _log_tail(path)
        checkpoint = {
            "seq": h_seq,
            "head_hash": h_hash,
            "matches_log": (
                h_seq == tail_seq and h_hash == tail_hash
                and not violations),
        }
    status = _rigor_policy.integrity_status(checkpoint)
    if status == "UNKNOWN":
        note = ("integrity status: UNKNOWN -- no external chain-head "
                "checkpoint published (publish-head); the chain verified "
                "locally only, which is not tamper-evidence. See "
                "pipeline/LEDGER-CHECKPOINT-PROPOSAL.md")
    elif status == "MISMATCH":
        note = ("integrity status: MISMATCH -- the ledger-published "
                "chain head disagrees with the log tail (or the chain "
                "has violations); investigate before trusting the log")
    else:
        note = ("integrity status: VERIFIED -- log tail matches the "
                "externally published chain head (this verifies the "
                "log against the checkpoint; the checkpoint's own "
                "independence is the operator's claim, not this "
                "check's)")
    print(note, file=sys.stderr)


def _cmd_verify(args: argparse.Namespace) -> int:
    violations = verify(args.path, witness_path=args.witness,
                        check_ledger=not args.no_ledger)
    if not violations:
        print(f"falsification chain OK: {args.path}")
    else:
        print(f"falsification chain BROKEN: {args.path}")
        for v in violations:
            print(f"  - {v}")
    _report_integrity_status(args.path, violations,
                             check_ledger=not args.no_ledger)
    return 1 if violations else 0


def _cmd_append(args: argparse.Namespace) -> int:
    try:
        fields = json.loads(Path(args.entry_file).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"append: cannot read entry file: {exc}", file=sys.stderr)
        return 2
    if not isinstance(fields, dict):
        print("append: entry file must contain a JSON object", file=sys.stderr)
        return 2
    try:
        sealed = append(args.path, fields, witness_path=args.witness)
    except (ValueError, OSError) as exc:
        print(f"append failed: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({"seq": sealed["seq"],
                      "entry_hash": sealed["entry_hash"]}))
    return 0


def _cmd_pin_legacy(args: argparse.Namespace) -> int:
    """Establish the legacy-prefix pin without appending an entry.

    Verifies the current prefix against the GENESIS anchor first;
    refuses to pin a prefix that already fails the anchor check.

    External anchoring (HIGH GENESIS-pin-bypass 2026-10-10, wave11):
    the pin is ALSO published to the proof-ledger (first-write-wins).
    The ledger publication is the real anchor -- the witness pin is a
    local cache. Refuses when a ledger pin already exists: the earliest
    pin is authoritative and a second pin is conflicting tamper
    evidence, never an update.
    """
    p = Path(args.path)
    wp = Path(args.witness)
    if not p.exists():
        print(f"pin-legacy: no log file: {p}", file=sys.stderr)
        return 2
    raw = p.read_text(encoding="utf-8")
    legacy, first = _legacy_prefix(raw)
    digest = _sha256_hex(legacy)
    if first is not None and first.get("prev_hash") != "GENESIS:" + digest:
        print("pin-legacy: REFUSED -- current legacy prefix does not "
              "match the GENESIS anchor (forgery already present); "
              "pinning it would bless the forgery", file=sys.stderr)
        return 1
    # The ledger anchor is per-log (see _ledger_applies_to): a scratch
    # log must not publish its pin to the production ledger.
    if not args.no_ledger and _ledger_applies_to(p):
        ok, msg = publish_pin_to_ledger(digest, None)
        if not ok:
            print(f"pin-legacy: ledger publish failed: {msg}",
                  file=sys.stderr)
            return 1
        print(msg)
    with open(p, "a+", encoding="utf-8") as fh:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        try:
            head = {}
            if wp.exists():
                try:
                    head = json.loads(wp.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    head = {}
            witness = {"schema": WITNESS_SCHEMA,
                       "seq": head.get("seq"),
                       "entry_hash": head.get("entry_hash"),
                       "chained_at": head.get("chained_at"),
                       "log": str(p),
                       "legacy_prefix_sha256": digest}
            wp.parent.mkdir(parents=True, exist_ok=True)
            with open(wp, "w", encoding="utf-8") as wf:
                fcntl.flock(wf.fileno(), fcntl.LOCK_EX)
                try:
                    wf.write(json.dumps(witness, sort_keys=True,
                                        ensure_ascii=False) + "\n")
                    wf.flush()
                    os.fsync(wf.fileno())
                finally:
                    fcntl.flock(wf.fileno(), fcntl.LOCK_UN)
        finally:
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
    print(json.dumps({"legacy_prefix_sha256": digest,
                      "legacy_lines": legacy.count(b"\n")}))
    return 0


def _cmd_publish_head(args: argparse.Namespace) -> int:
    """Publish the current chain head (seq + entry_hash) to the ledger.

    Latest-wins tripwire: verify() reports a log tail that diverges
    from or falls behind the ledger-published head. A knowledgeable
    attacker who also publishes a head leaves a visible assertion in
    the shared ledger -- unlike the silent witness rewrite.
    """
    p = Path(args.path)
    if not p.exists():
        print(f"publish-head: no log file: {p}", file=sys.stderr)
        return 2
    tail_seq = tail_hash = None
    for ln in p.read_text(encoding="utf-8").split("\n"):
        ln = ln.strip()
        if not ln:
            continue
        try:
            obj = json.loads(ln)
        except json.JSONDecodeError:
            continue
        if _is_chained(obj):
            tail_seq = obj.get("seq")
            tail_hash = obj.get("entry_hash")
    if not isinstance(tail_seq, int) or not tail_hash:
        print("publish-head: no chained entries yet -- nothing to "
              "publish", file=sys.stderr)
        return 1
    # Per-log scoping (see _ledger_applies_to): a scratch log must not
    # publish its head to the production ledger.
    if not _ledger_applies_to(p):
        print("publish-head: skipped -- ledger anchor does not apply "
              f"to {p} (not the production log and PL_LEDGER unset)")
        return 0
    ok, msg = publish_head_to_ledger(tail_seq, tail_hash)
    print(msg if ok else f"publish-head failed: {msg}",
          file=sys.stderr if not ok else sys.stdout)
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="pipeline.falsification")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub_verify = sub.add_parser("verify", help="verify the hash chain")
    sub_verify.add_argument("--path", default=str(DEFAULT_PATH),
                            help="falsification log path")
    sub_verify.add_argument("--witness", default=str(DEFAULT_WITNESS_PATH),
                            help="chain-head witness path")
    ap_append = sub.add_parser("append", help="append a chained entry")
    ap_append.add_argument("--path", default=str(DEFAULT_PATH),
                           help="falsification log path")
    ap_append.add_argument("--witness", default=str(DEFAULT_WITNESS_PATH),
                           help="chain-head witness path")
    ap_append.add_argument("--entry-file", required=True,
                           help="JSON file containing the entry object")
    ap_pin = sub.add_parser("pin-legacy",
                            help="pin the legacy-prefix hash in the witness")
    ap_pin.add_argument("--path", default=str(DEFAULT_PATH),
                        help="falsification log path")
    ap_pin.add_argument("--witness", default=str(DEFAULT_WITNESS_PATH),
                        help="chain-head witness path")
    ap_pin.add_argument("--no-ledger", action="store_true",
                        help="do not publish the pin to the proof-ledger")
    ap_head = sub.add_parser("publish-head",
                             help="publish the chain head to the ledger")
    ap_head.add_argument("--path", default=str(DEFAULT_PATH),
                         help="falsification log path")
    sub_verify.add_argument("--no-ledger", action="store_true",
                            help="skip the proof-ledger external-anchor check")
    args = ap.parse_args(argv)
    if args.cmd == "verify":
        return _cmd_verify(args)
    if args.cmd == "pin-legacy":
        return _cmd_pin_legacy(args)
    if args.cmd == "publish-head":
        return _cmd_publish_head(args)
    return _cmd_append(args)


if __name__ == "__main__":
    raise SystemExit(main())
