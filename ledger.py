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


def _emit_envelope(rec: dict) -> dict:
    """Seal the chained record into envelopes.jsonl. Returns the envelope."""
    p = Path(ENVELOPES_PATH)
    lk = integrity._locked(p)
    try:
        envs = E.read_envelopes(p)
        prev = envs[-1]["seal"] if envs else E.GENESIS
        status = "claimed" if rec.get("status") == "invalid" else "established"
        env = E.wrap(actor=rec.get("source_id") or "unknown",
                     claim_id=rec.get("execution_id"),
                     status=status,
                     payload=rec,
                     prev_hash=prev)
        with open(p, "a") as f:
            f.write(E.canonical(env) + "\n")
        return env
    finally:
        lk.close()


FLOAT_TAG = "$float"


def _encode_floats(obj):
    """Recursively encode floats as tagged strings: float f -> {"$float": repr(f)}.

    LEDGER-FLOAT-1 (2026-10-08): the envelope spec forbids floats absolutely
    ("No floats, ever" — cross-implementation contract shared with the Rust
    reference, RECEIPT-ENVELOPE.md), but TaskFeatures carries float fields
    (precision_requirement etc.) and float values in extra/budget/cost.
    record() used to crash in _emit_envelope with EnvelopeError.

    Policy (decided 2026-10-08, ADR-FLOAT-1): canonical tagged encoding at
    the record() boundary, BEFORE chaining, so the chained record and the
    envelope payload are byte-identical and payload_hash covers exactly
    what the ledger holds. repr() is the shortest round-trip form for IEEE
    754 doubles, so decoding is exact. The tagged form (not a bare string)
    keeps the encoding self-describing and unambiguous in arbitrary nests
    like extra/cost, where the schema does not declare types.

    Rejected alternative: rejection at record() time. Fail-closed, but it
    would hard-fail the hot path — any real task with precision_requirement
    > 0.0 could never be recorded. Encoding preserves the audit trail.

    The envelope's own _reject_floats stays in place as backstop: if a raw
    float ever reaches envelope.canonical, it still raises — the ledger is
    asserting its encoding discipline, not relaxing the transport contract.
    """
    if isinstance(obj, float):
        return {FLOAT_TAG: repr(obj)}
    if isinstance(obj, dict):
        return {k: _encode_floats(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_encode_floats(v) for v in obj]
    return obj


class FloatTagError(ValueError):
    """Raised when a {"$float": s} dict cannot be decoded fail-closed.

    NIH-FIND-3 (2026-10-08): the tagged encoding has no structural
    collision guard — a legitimate payload dict {"$float": s} is
    indistinguishable from an encoded float at the byte level. Decode
    therefore validates strictly: s must parse as a float AND be
    exactly repr(f). Anything else raises here instead of guessing.
    """


def _decode_floats(obj):
    """Inverse of _encode_floats: {"$float": s} -> float(s), strictly.

    Tag-collision guard (NIH-FIND-3): the tag fires only when s is the
    exact repr() form _encode_floats would have emitted. A string that
    float() parses but repr() never emits ("1e3", "  3.5 ") is not a
    legitimate encoding and raises FloatTagError — as does a non-float
    string ("not-a-float"), which previously escaped as a bare
    ValueError from float().

    Residual honest gap: a legitimate user payload whose string is
    already repr-form, e.g. {"$float": "3.14"} meant as a dict, still
    decodes to 3.14 — it is byte-identical to an encoded float and no
    decode-side check can tell intent apart. Readers that need to
    distinguish must escape such dicts before record() (see
    ADR-FLOAT-1 amendment).
    """
    if isinstance(obj, dict):
        if set(obj.keys()) == {FLOAT_TAG} and isinstance(obj[FLOAT_TAG], str):
            s = obj[FLOAT_TAG]
            try:
                f = float(s)
            except ValueError:
                raise FloatTagError(
                    f"ledger: $float tag value {s!r} does not parse as a "
                    "float — refusing to guess (NIH-FIND-3 tag-collision guard)"
                )
            if repr(f) != s:
                raise FloatTagError(
                    f"ledger: $float tag value {s!r} is not repr-form "
                    f"(repr() gives {repr(f)!r}) — refusing to guess "
                    "(NIH-FIND-3 tag-collision guard)"
                )
            return f
        return {k: _decode_floats(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_decode_floats(v) for v in obj]
    return obj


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
    rec = _encode_floats(rec)  # LEDGER-FLOAT-1: canonical float encoding
    rec = integrity.append_chained(LEDGER_PATH, rec)
    _emit_envelope(rec)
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
