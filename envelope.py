"""
lucidota-receipt/1 envelope — Python glue port.

This is NOT a second envelope. It is a byte-faithful port of
~/workspace/proof-ledger/rs/src/envelope.rs (the reference implementation):
the same fixed fields, the same canonical JSON (keys sorted, compact
separators, no floats), the same sha256 constructions for payload_hash and
seal, the same HMAC-SHA256 `sig` ("HS256:<hex>") keyed by the authority key,
the same status vocabulary, the same GENESIS-anchored prev_hash chain.

The authority key lives in $PL_SIG_KEY or ~/workspace/keys/PL_SIG_KEY
(mode 600). It is read at call time, never logged, never embedded in
errors. verify() REQUIRES a valid sig — fail closed (closes
RT-2026-10-08-ENV-1 in this port too).

Cross-language equivalence is PROVEN, not asserted: compute/envelope_test.py
wraps with this module and verifies with the Rust `pl` binary, and wraps
with `pl` and verifies here. If either direction ever diverges, the test
fails and the port is wrong — fix the port, never the envelope.

Rust-first doctrine: compute/ is Python by design (router/governor live
here); this module exists only because compute/ledger.py ingests here.
"""
from __future__ import annotations

import hashlib
import hmac as _hmac
import json
import os
from pathlib import Path

ENV_VERSION = "lucidota-receipt/1"
GENESIS = "GENESIS"
STATUSES = ("claimed", "established", "authorized")
SIG_ALG = "HS256"
_SIG_KEY_PATH = Path("/home/hatch/workspace/keys/PL_SIG_KEY")


class EnvelopeError(ValueError):
    """Any envelope construction or verification failure."""


def _sig_key() -> bytes:
    """Read the 32-byte authority key (hex in the locked file).

    The value is never logged or embedded in errors.
    """
    p = os.environ.get("PL_SIG_KEY") or str(_SIG_KEY_PATH)
    try:
        t = Path(p).read_text().strip()
    except OSError:
        raise EnvelopeError(
            "envelope: authority key unavailable — cannot mint or "
            "authenticate envelopes")
    if len(t) != 64 or any(c not in "0123456789abcdefABCDEF" for c in t):
        raise EnvelopeError("envelope: authority key malformed")
    return bytes.fromhex(t)


def _sign(canonical_nosig: str, key: bytes) -> str:
    return SIG_ALG + ":" + _hmac.new(
        key, canonical_nosig.encode("utf-8"), hashlib.sha256).hexdigest()


def _check_sig(sig: str, canonical_nosig: str, key: bytes) -> None:
    if not isinstance(sig, str) or ":" not in sig:
        raise EnvelopeError("envelope: malformed sig (want \"ALG:hex\")")
    alg, hexsig = sig.split(":", 1)
    if alg != SIG_ALG:
        raise EnvelopeError(
            f"envelope: unsupported sig alg {alg!r} (only {SIG_ALG!r})")
    try:
        got = bytes.fromhex(hexsig)
    except ValueError:
        raise EnvelopeError("envelope: sig is not hex")
    want = bytes.fromhex(_sign(canonical_nosig, key).split(":", 1)[1])
    if not _hmac.compare_digest(got, want):
        raise EnvelopeError(
            "envelope: sig mismatch — envelope NOT sealed by the authority key")


def _reject_floats(obj, where: str = "payload"):
    if isinstance(obj, float):
        raise EnvelopeError(f"envelope: floats are not permitted ({where})")
    if isinstance(obj, dict):
        for k, v in obj.items():
            _reject_floats(v, f"{where}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            _reject_floats(v, f"{where}[{i}]")


_I64_MIN = -(2 ** 63)
_I64_MAX = 2 ** 63 - 1


def _reject_out_of_range_ints(obj, where: str = "payload"):
    """Enforce the i64 interop contract (PL-REQ-019, XIMPL-2).

    The Rust reference cannot represent integers outside i64/u64 (serde_json
    without arbitrary_precision parses >u64 as f64 and rejects it). Payloads
    MUST NOT carry integers outside [-2^63, 2^63-1]; fail closed at
    canonicalization time. Note bool is an int subclass — excluded.
    """
    if isinstance(obj, bool):
        return
    if isinstance(obj, int):
        if not (_I64_MIN <= obj <= _I64_MAX):
            raise EnvelopeError(
                f"envelope: integer out of i64 interop range ({where}): "
                f"value has {obj.bit_length()} bits")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            _reject_out_of_range_ints(v, f"{where}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            _reject_out_of_range_ints(v, f"{where}[{i}]")


def canonical(obj) -> str:
    """Canonical JSON: keys sorted, compact separators, raw UTF-8, no floats,
    integers pinned to the i64 interop range (PL-REQ-019, XIMPL-2).

    ensure_ascii=False is REQUIRED: the reference (Rust) canonicalizes to
    raw UTF-8 bytes. ensure_ascii=True would emit \\uXXXX escapes and break
    cross-implementation hash identity (XIMPL-1, 2026-10-08)."""
    _reject_floats(obj)
    _reject_out_of_range_ints(obj)
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False)


def _sha(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def wrap(actor: str, claim_id: str, status: str, payload: dict,
         prev_hash: str = GENESIS, ts: str = "") -> dict:
    """Seal a payload into an envelope. Mirrors envelope::wrap exactly."""
    if not actor:
        raise EnvelopeError("envelope: actor is required")
    if not claim_id:
        raise EnvelopeError("envelope: claim_id is required")
    if status not in STATUSES:
        raise EnvelopeError(
            f"envelope: status must be one of {STATUSES}, got {status!r}")
    if not isinstance(payload, dict):
        raise EnvelopeError("envelope: payload must be an object")
    if not ts:
        from datetime import datetime, timezone
        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    env = {
        "env": ENV_VERSION,
        "ts": ts,
        "actor": actor,
        "claim_id": claim_id,
        "status": status,
        "payload": payload,
        "payload_hash": _sha(canonical(payload)),
        "prev_hash": prev_hash,
    }
    # sig BEFORE seal: the seal covers the sig, binding the signature
    # into the chain.
    env["sig"] = _sign(canonical(env), _sig_key())
    env["seal"] = _sha(canonical(env))
    return env


def verify(env: dict) -> None:
    """Verify one envelope. Mirrors envelope::verify exactly.

    The authority sig is REQUIRED — missing/malformed/invalid sig is a
    hard failure (fail closed). There is no legacy path: an envelope that
    cannot prove it was sealed by the authority key is not authenticable.
    """
    if not isinstance(env, dict):
        raise EnvelopeError("envelope: must be an object")
    if env.get("env") != ENV_VERSION:
        raise EnvelopeError(f"envelope: unsupported env version {env.get('env')!r}")
    status = env.get("status")
    if not isinstance(status, str) or status not in STATUSES:
        raise EnvelopeError(f"envelope: bad status {status!r}")
    # AUTHENTICITY FIRST, before the payload binding.
    sig = env.get("sig")
    if not isinstance(sig, str):
        raise EnvelopeError(
            "envelope: missing sig — envelope not sealed by the authority key")
    nosig = {k: v for k, v in env.items() if k not in ("seal", "sig")}
    _check_sig(sig, canonical(nosig), _sig_key())
    payload = env.get("payload")
    if not isinstance(payload, dict):
        raise EnvelopeError("envelope: payload must be an object")
    if _sha(canonical(payload)) != env.get("payload_hash"):
        raise EnvelopeError("envelope: payload_hash mismatch — payload tampered")
    no_seal = {k: v for k, v in env.items() if k != "seal"}
    if _sha(canonical(no_seal)) != env.get("seal"):
        raise EnvelopeError("envelope: seal mismatch — envelope tampered")


def verify_chain(envs: list, start_prev: str = GENESIS) -> None:
    """Verify a sequence: each envelope valid and prev_hash linked.

    start_prev anchors the first envelope's expected prev_hash: GENESIS
    for a fresh chain, or the seal of the last pre-sig envelope when
    verifying the signed suffix of a two-tier (pre-sig + signed) chain
    (RT-2026-10-08-TWOTIER-1). Python-side extension of the envelope.rs
    port — wire format unchanged.
    """
    prev = start_prev
    for i, e in enumerate(envs):
        try:
            verify(e)
        except EnvelopeError as ex:
            raise EnvelopeError(f"envelope {i}: {ex}")
        ph = e.get("prev_hash")
        if ph != prev:
            raise EnvelopeError(
                f"envelope {i}: chain break — prev_hash {ph!r} != {prev!r}")
        prev = e.get("seal")


def read_envelopes(path) -> list:
    """Strict read of an envelopes.jsonl file (invalid line -> raise)."""
    from pathlib import Path
    p = Path(path)
    if not p.exists():
        return []
    envs = []
    for ln, line in enumerate(p.read_text().splitlines(), 1):
        t = line.strip()
        if not t:
            continue
        try:
            v = json.loads(t)
        except Exception as ex:
            raise EnvelopeError(f"envelopes line {ln}: invalid JSON: {ex}")
        if not isinstance(v, dict):
            raise EnvelopeError(f"envelopes line {ln}: top-level must be an object")
        envs.append(v)
    return envs
