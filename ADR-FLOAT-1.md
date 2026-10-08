# ADR-FLOAT-1: Float serialization policy for ledger envelope transport

Date: 2026-10-08. Decided by: ledger-float-1-design lane (wave-9).
Finding: LEDGER-FLOAT-1 (OPEN, MEDIUM) in `falsification.jsonl`.

## Context

The receipt-envelope spec (`proof-ledger/RECEIPT-ENVELOPE.md`) forbids
floats absolutely ("No floats, ever") — a cross-implementation contract
shared with the Rust reference (`proof-ledger/rs/src/envelope.rs`),
enforced by `envelope._reject_floats`. But `contracts.TaskFeatures`
carries float fields (`precision_requirement`,
`retrieval_requirement`, `code_requirement`, `tool_requirement`) and
arbitrary float values in `extra`/`budget` (and `Execution.cost`).
`ledger.record()` chained the raw record then crashed in
`_emit_envelope` with `EnvelopeError` — any `execute_with_fallback`
call with a real task (precision_requirement > 0.0) could never be
recorded. Production burn lane uses `R.execute` (no task_features), so
it had not hit this; the strategies test suite exposed it.

## Decision

Canonical tagged encoding at the `record()` boundary, BEFORE chaining:
every float `f` becomes `{"$float": repr(f)}`, recursively, via
`ledger._encode_floats`. Consequences:

- The chained record and the envelope payload are the same object
  graph; `payload_hash` covers exactly what the ledger holds.
- `repr()` is the shortest round-trip form for IEEE 754 doubles, so
  `_decode_floats` restores values exactly (verified: 0.75, 0.9, 1e300,
  nan, inf).
- The tagged form (not a bare string) is self-describing and
  unambiguous in arbitrary nests (`extra`, `cost`), where the schema
  does not declare types. A bare `"0.75"` string would be
  indistinguishable from a genuine string on read-back.
- The transport contract is untouched: `envelope.py` is unchanged and
  `_reject_floats` remains as backstop — if a raw float ever reaches
  `envelope.canonical`, it still raises. The ledger asserts its
  encoding discipline; it does not relax the envelope.
- NaN/±inf encode deterministically (`"nan"`, `"inf"`, `"-inf"`) as
  strings; they are JSON-safe because they are strings, not numbers.

## Rejected alternative

Rejection at `record()` time (fail closed on float-bearing
task_features). Rejected because it hard-fails the hot path: the
common case (a real routing task with precision_requirement > 0.0)
would raise instead of recording, silently (from the operator's view)
dropping production executions from the audit trail. Encoding
preserves the trail; the no-floats invariant still holds at the
envelope layer.

## Amendment 2026-10-08 (NIH-FIND-3 — decode-side tag-collision guard)

The "unambiguous" claim above was overstated. A collision probe
(`nih-find-3-float-tag` lane, wave-21) CONFIRMED: a legitimate user
payload containing `{"$float": "3.14"}` as a genuine dict decodes to the
float `3.14` — silent type corruption with no error. `{"$float":
"not-a-float"}` raised a bare `ValueError` from `float()`, and
float-parseable-but-non-repr-form strings (`"  3.5 "`, `"1e3"`) decoded
silently.

Fix landed (decode side only, `ledger._decode_floats`): a `{"$float":
s}` dict decodes only when `s` parses as a float AND equals `repr(f)`.
Anything else raises `FloatTagError` (a `ValueError` subclass)
fail-closed instead of guessing. The envelope `_reject_floats`
backstop is untouched.

Residual honest gap: a user payload whose string is already repr-form
(`{"$float": "3.14"}` meant as a dict) is byte-identical to an encoded
float and still decodes to `3.14` — no decode-side check can
distinguish intent. Readers that need to distinguish such dicts must
escape them before `record()`. A future encode-side escape hatch is
the clean fix; it is deferred because it would change the chained
wire format.

## Evidence

`ledger_float_tests.py`: 14/14 green, including the failing-first
reproduction of the exact crash input, exact round-trips, nested
`extra`, nan/inf, non-float passthrough (int/bool/str/None, including
the string `"0.75"` not being confused with the tag), envelope-backstop
still rejecting raw floats, chained-record == envelope-payload, and
envelope chain verification after float-bearing records. Regression:
court_identity 35/35, envelope interop ALL OK, strategies 22/22,
errors 18/18.
