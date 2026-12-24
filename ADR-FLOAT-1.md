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

## Addendum 2026-11-24 (FSX-103 — adjudication of the repr-form residual)

Question put: the residual left open by the NIH-FIND-3 amendment — a
user payload whose string is already repr-form (`{"$float": "3.14"}`
meant as a genuine dict) is byte-identical to an encoded float and
decodes to `3.14` — accept it, or design the encode-side escape?

**Decision: ACCEPT the residual. No encode-side escape is adopted.**

Reasoning, from the record:

1. The ambiguity is information-theoretic, not an implementation bug.
   The two meanings have identical bytes; no decode-side rule can
   separate them, and the decode side is already fail-closed for every
   non-repr-form case (`FloatTagError`, NIH-FIND-3 fix,
   falsification seq 93). What remains is a single narrow shape: a
   one-key dict `{"$float": <repr-form string>}` authored as data.
2. Exposure is one read path, and it is system-written. The seq-93
   note "_decode_floats has no production callers" was superseded by
   wave-39 (falsification seq 126): `dispatch._load_events`
   (dispatch.py) now decodes `dispatches.jsonl` for staleness
   arithmetic. Dispatch events are written by this codebase's own
   writers, which encode genuine floats with the tag; no writer in
   the estate emits a genuine untagged `{"$float": ...}` dict, and no
   arbitrary-user-payload path feeds that reader. The residual is
   therefore unreachable on every current production path.
3. The escape's cost is paid by every record, forever, to protect a
   shape no current writer produces (see wire-format impact below).

Conditions attached to acceptance (re-adjudication triggers): if any
future caller decodes records whose payloads are authored outside
this codebase's own writers (external/user-supplied records), this
decision must be revisited BEFORE that caller ships; the escape
design sketched below is the starting point. The `FloatTagError`
fail-closed behaviour for non-repr-form tags is load-bearing and
must not be relaxed.

Escape design considered and NOT adopted: on encode, wrap any
genuine user dict that itself contains a `$float` key in a second
tag (e.g. `{"$dict": {...}}`), recursively, so the bare tagged form
only ever denotes an encoded float. Rejected for this adjudication
because of the wire-format impact below, not because the design is
unsound.

**Wire-format impact, stated both ways:**

- Accepting (adopted): ZERO. The chained wire format is unchanged —
  `{"$float": repr(f)}` remains the only float encoding; all
  existing chained bytes (ledger, executions, envelopes,
  falsification, dispatches) stay byte-stable and verifiable, and
  the Python↔Rust byte parity proven in wave-37 (falsification
  seq 111) is preserved. No migration, no dual-decode window.
- The rejected escape: HIGH. It changes the encode side of the
  chained wire format, so every chained record written after the
  change differs in form from the ~5,100 envelope records and all
  other chained logs written since wave-9; decoders would have to
  dual-accept both forms permanently (the old form can never be
  retired, because append-only chains are never rewritten), the
  Rust reference implementation would need the same change to keep
  byte parity, and every chain would need a fresh parity proof.

Evidence for this addendum: `falsification.jsonl` seq 67
(LEDGER-FLOAT-1), seq 77 (-FIX), seq 93 (NIH-FIND-3 residual_gap),
seq 111 (wave-37 parity), seq 126 (wave-39 dispatch decode caller);
`ledger_float_tests.py` re-run at adjudication: 25/25 green
(2026-11-24, factory lane A / FSX-103).

## Evidence

`ledger_float_tests.py`: 14/14 green, including the failing-first
reproduction of the exact crash input, exact round-trips, nested
`extra`, nan/inf, non-float passthrough (int/bool/str/None, including
the string `"0.75"` not being confused with the tag), envelope-backstop
still rejecting raw floats, chained-record == envelope-payload, and
envelope chain verification after float-bearing records. Regression:
court_identity 35/35, envelope interop ALL OK, strategies 22/22,
errors 18/18.
