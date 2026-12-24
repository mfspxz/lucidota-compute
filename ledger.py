"""
Universal append-only execution ledger.

This is the canonical execution stream for ALL compute sources.
Provider-specific logs (e.g. ~/workspace/nvidia-usage/calls.jsonl) are
legacy views; this ledger is the universal one the router learns from.

Identity gate (RT-2026-10-08-IDENT-1): record() rejects unidentified
executions at ingest — empty source_id, empty request_hash, or output
lacking input_ref raise UnidentifiedExecutionError and chain nothing.

Envelope adoption (RECEIPT-ENVELOPE.md): every recorded execution emits a
lucidota-receipt/1 envelope to envelopes.jsonl. verify_envelopes()
applies per-envelope tiered strictness (RT-2026-10-08-TWOTIER-1): chain
linkage is verified uniformly across every envelope; signed envelopes
must authenticate (sig verified); unsigned envelopes verify
integrity-only and are reported honestly as such. Tier is a property of
the envelope (sig present or not), never timestamps.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from contracts import Execution

import envelope as E
import integrity

LEDGER_PATH = Path(__file__).resolve().parent / "executions.jsonl"
ENVELOPES_PATH = Path(__file__).resolve().parent / "envelopes.jsonl"


class UnidentifiedExecutionError(ValueError):
    """Execution rejected at ingest: identity fields missing or unbound."""


def request_hash_for(source_id: str, prompt: str) -> str:
    """Deterministic 64-hex identity binding for (source, prompt)."""
    return hashlib.sha256(
        f"{source_id}\x00{prompt}".encode("utf-8")).hexdigest()


def _check_envelope_integrity(env: dict) -> None:
    """Integrity-only verification for unsigned envelopes.

    Mirrors envelope.verify minus the authority-sig requirement: version,
    status, payload binding, and seal are all still checked. An unsigned
    envelope can never attain authenticated status, but tampering with
    one is detected exactly like tampering with a signed one.
    """
    if not isinstance(env, dict):
        raise E.EnvelopeError("envelope: must be an object")
    if env.get("env") != E.ENV_VERSION:
        raise E.EnvelopeError(
            f"envelope: unsupported env version {env.get('env')!r}")
    status = env.get("status")
    if not isinstance(status, str) or status not in E.STATUSES:
        raise E.EnvelopeError(f"envelope: bad status {status!r}")
    payload = env.get("payload")
    if not isinstance(payload, dict):
        raise E.EnvelopeError("envelope: payload must be an object")
    if E._sha(E.canonical(payload)) != env.get("payload_hash"):
        raise E.EnvelopeError(
            "envelope: payload_hash mismatch — payload tampered")
    no_seal = {k: v for k, v in env.items() if k != "seal"}
    if E._sha(E.canonical(no_seal)) != env.get("seal"):
        raise E.EnvelopeError("envelope: seal mismatch — envelope tampered")


def _outbox_path() -> Path:
    """Outbox intent log beside the envelopes file (derived from
    ENVELOPES_PATH so path redirection isolates it too)."""
    return Path(ENVELOPES_PATH).with_name("envelopes-outbox.jsonl")


def _append_fsync(path: Path, line: str) -> None:
    with open(path, "a", encoding="utf-8") as f:
        f.write(line + "\n")
        f.flush()
        os.fsync(f.fileno())


def _emit_envelope(rec: dict) -> dict:
    """Seal the chained record into envelopes.jsonl. Returns the envelope.

    Idempotent by execution_id (claim_id): if an envelope for this
    execution already exists it is returned unchanged — reconcile /
    retry can never create a second envelope for one execution."""
    p = Path(ENVELOPES_PATH)
    lk = integrity._locked(p)
    try:
        envs = E.read_envelopes(p)
        for env in envs:
            if env.get("claim_id") == rec.get("execution_id"):
                return env
        prev = envs[-1]["seal"] if envs else E.GENESIS
        status = "claimed" if rec.get("status") == "invalid" else "established"
        env = E.wrap(actor=rec.get("source_id") or "unknown",
                     claim_id=rec.get("execution_id"),
                     status=status,
                     payload=rec,
                     prev_hash=prev)
        _append_fsync(p, E.canonical(env))
        return env
    finally:
        lk.close()


def reconcile_outbox() -> dict:
    """Close every record-without-envelope gap (row 224).

    For each outbox intent not marked done: if the chained record is
    absent (crash before append), chain it from the intent; then emit
    its envelope (idempotent by execution_id) and mark done. Also
    backfills envelopes for pre-outbox chained records that lack one.
    Never creates a second execution or a second envelope. Returns
    counts {intents_completed, records_chained, envelopes_backfilled}."""
    out = {"intents_completed": 0, "records_chained": 0,
           "envelopes_backfilled": 0}
    ledger_p, env_p, outbox_p = Path(LEDGER_PATH), Path(ENVELOPES_PATH), _outbox_path()

    def chained_records() -> dict:
        recs = {}
        if ledger_p.exists():
            for line in ledger_p.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                try:
                    r = json.loads(line)
                except Exception:
                    continue
                if isinstance(r, dict) and r.get("execution_id"):
                    recs.setdefault(r["execution_id"], r)
        return recs

    def enveloped_ids() -> set:
        return {e.get("claim_id") for e in E.read_envelopes(env_p)}

    intents, done = {}, set()
    if outbox_p.exists():
        for line in outbox_p.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except Exception:
                continue
            if row.get("done"):
                done.add(row.get("execution_id"))
            elif row.get("execution_id"):
                intents[row["execution_id"]] = row.get("record") or {}

    for execution_id, intent_rec in intents.items():
        if execution_id in done:
            continue
        recs = chained_records()
        if execution_id not in recs:
            rec = integrity.append_chained(ledger_p, dict(intent_rec))
            out["records_chained"] += 1
        else:
            rec = recs[execution_id]
        if execution_id not in enveloped_ids():
            _emit_envelope(rec)
            out["envelopes_backfilled"] += 1
        _append_fsync(outbox_p, json.dumps(
            {"execution_id": execution_id, "done": True}, sort_keys=True))
        out["intents_completed"] += 1

    # Pre-outbox split-append survivors: chained, never enveloped.
    have = enveloped_ids()
    for execution_id, rec in chained_records().items():
        if execution_id not in have:
            _emit_envelope(rec)
            out["envelopes_backfilled"] += 1
    return out


# Float codec lives in integrity.py (wave-37 pl-chained-parity-decisions moved
# the LEDGER-FLOAT-1 encoding to the append_chained boundary so every chained
# log is covered). Re-exported here for existing readers (ledger_float_tests).
from integrity import FLOAT_TAG, FloatTagError, _decode_floats, _encode_floats


def _has_visible_identity(value: object) -> bool:
    """True iff value is a str containing at least one character that is
    neither whitespace nor a Unicode format character (Cf).

    str.strip() is NOT sufficient: it leaves Cf format characters in place,
    so a visually-empty identity like U+200B (ZWSP) would pass as
    identified (RT5-2026-10-08-ZWSP-BYPASS). Non-strings are never
    identities (RT5-2026-10-08-NONSTR-SRCID) — this returns False instead
    of raising AttributeError, so the gate fails closed with
    UnidentifiedExecutionError."""
    if not isinstance(value, str):
        return False
    for ch in value:
        if ch.isspace():
            continue
        if unicodedata.category(ch) == "Cf":
            continue
        return True
    return False


def record(execution: Execution) -> dict:
    """
    Append an Execution to the universal ledger with hash-chain integrity
    (RT-C1) and emit its receipt envelope (RECEIPT-ENVELOPE.md).

    Identity gate (RT-2026-10-08-IDENT-1): unidentified executions are
    rejected at ingest and chain nothing. Signature unchanged: takes
    Execution, returns the record dict as written (now including _seq /
    _prev_hash / _record_hash). Legacy unchained records already in the
    file become the genesis anchor.
    """
    if not _has_visible_identity(execution.source_id):
        raise UnidentifiedExecutionError(
            "ledger.record: source_id without visible identity — execution "
            "unidentified, rejected at ingest")
    if not _has_visible_identity(execution.request_hash):
        raise UnidentifiedExecutionError(
            "ledger.record: request_hash without visible identity — "
            "execution unidentified, rejected at ingest")
    if execution.raw_output_ref and not execution.input_ref:
        raise UnidentifiedExecutionError(
            "ledger.record: output without input_ref — provenance unbound, "
            "rejected at ingest")
    rec = execution.to_dict()
    # Atomic commit via outbox (row 224): the intent (full record,
    # keyed execution_id) is fsynced BEFORE the chained append, so a
    # kill at any point leaves either nothing, an intent reconcile can
    # chain+envelope, or a chained record reconcile can envelope —
    # never a silent record-without-envelope. _emit_envelope is
    # idempotent by execution_id; the done marker closes the intent.
    _append_fsync(_outbox_path(), json.dumps(
        {"execution_id": rec.get("execution_id"), "record": rec},
        sort_keys=True, default=str))
    # Float encoding + i64 pin happen inside integrity.append_chained
    # (wave-37: LEDGER-FLOAT-1 boundary moved to the chain so every chained
    # log is covered). _encode_floats is idempotent; the chained record and
    # the envelope payload stay byte-identical.
    rec = integrity.append_chained(LEDGER_PATH, rec)
    _emit_envelope(rec)
    _append_fsync(_outbox_path(), json.dumps(
        {"execution_id": rec.get("execution_id"), "done": True},
        sort_keys=True))
    return rec


def verify_envelopes(path: str | Path | None = None) -> tuple[bool, str]:
    """Verify the envelope chain with per-envelope tiered strictness.

    Chain linkage (prev_hash == previous seal, GENESIS-anchored) is
    verified uniformly across every envelope — the tamper-detection
    backbone. Then each envelope is verified at its own tier: signed
    envelopes must authenticate (full envelope.verify), unsigned
    envelopes verify integrity-only and are reported honestly as such.
    Returns (ok, detail); detail carries honest tier counts on success
    and the failing tier on failure.
    """
    p = Path(path or ENVELOPES_PATH)
    try:
        envs = E.read_envelopes(p)
    except E.EnvelopeError as ex:
        return False, f"envelope read failed: {ex}"
    prev = E.GENESIS
    for i, e in enumerate(envs):
        if e.get("prev_hash") != prev:
            return False, (
                f"envelope {i}: chain break — prev_hash "
                f"{e.get('prev_hash')!r} != expected {prev!r}")
        prev = e.get("seal")
    n_signed = n_unsigned = 0
    for i, e in enumerate(envs):
        if isinstance(e.get("sig"), str):
            try:
                E.verify(e)
            except E.EnvelopeError as ex:
                return False, f"envelope {i} (authenticity tier): {ex}"
            n_signed += 1
        else:
            try:
                _check_envelope_integrity(e)
            except E.EnvelopeError as ex:
                return False, f"envelope {i} (integrity tier): {ex}"
            n_unsigned += 1
    return True, (
        f"envelope chain OK ({len(envs)} envelopes: "
        f"{n_signed} signed/authentic, {n_unsigned} unsigned integrity-only)")


def envelope_coverage() -> dict:
    """Honest adoption reporting: executions vs envelopes present."""
    return {"executions": count(),
            "envelopes": len(E.read_envelopes(Path(ENVELOPES_PATH)))}


def count() -> int:
    p = Path(LEDGER_PATH)
    if not p.exists():
        return 0
    with open(p) as f:
        return sum(1 for _ in f)


def ingest_legacy_nvidia(calls_path: str | None = None,
                         limit: int | None = None) -> int:
    """
    Backfill: convert the legacy nvidia-usage/calls.jsonl stream into
    universal Execution records. One-way; legacy file untouched.

    Legacy calls carry no request hash, so each backfilled record gets an
    honestly-derived identity (identity_provenance: legacy-derived) —
    never an empty one (RT-2026-10-08-IDENT-1).
    """
    p = Path(calls_path or "/home/hatch/workspace/nvidia-usage/calls.jsonl")
    if not p.exists():
        return 0
    n = 0
    with open(p) as f:
        for line in f:
            if limit is not None and n >= limit:
                break
            line = line.strip()
            if not line:
                continue
            try:
                c = json.loads(line)
            except Exception:
                continue
            status = {"ok": "success", "error": "error"}.get(
                c.get("status"), c.get("status", "unknown"))
            call_id = c.get("call_id") or f"legacy-{n}"
            ex = Execution(
                execution_id=call_id,
                source_id="nvidia-nim-hosted",
                request_hash=request_hash_for("nvidia-nim-hosted", call_id),
                configuration={"model": c.get("model"),
                               "max_tokens_requested": c.get("max_tokens_requested"),
                               "identity_provenance": "legacy-derived"},
                status=status,
                output_tokens=c.get("completion_tokens"),
                latency_ms=c.get("latency_ms"),
                cost={"prompt_tokens": c.get("prompt_tokens"),
                      "total_tokens": c.get("total_tokens"),
                      "purpose": c.get("purpose"),
                      "task_class": c.get("task_class")},
                error={"message": c.get("error")} if c.get("error") else None,
                created_at=c.get("timestamp", ""),
            )
            record(ex)
            n += 1
    return n


if __name__ == "__main__":
    import sys as _s
    if "--ingest-nvidia" in _s.argv:
        print("ingested:", ingest_legacy_nvidia())
    else:
        print("universal executions:", count())
