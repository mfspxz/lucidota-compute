# LEDGER-CONTRACT.md — pipeline ↔ append-only ledger contract (PIPE-008)

Pinned by `ledger_contract_test.py` (9 tests). `ledger.py` and `envelope.py`
are READ-ONLY anchors; a failing pin BLOCKS the pipeline — the contract is
never "fixed" by pipeline code.

## Symbols

| Symbol | Meaning |
|---|---|
| `R` | One ledger record: the dict `ledger.record()` returns and appends |
| `_seq` | 0-based append position of `R` in `executions.jsonl` |
| `_prev_hash` | `_record_hash` of the previous record (GENESIS-anchored at start) |
| `_record_hash` | sha256 over (prev, seq, canonical record bytes) — the chain link |
| `E` | One `lucidota-receipt/1` envelope sealing `R`, appended to `envelopes.jsonl` |
| `claim_id` | Envelope field bound to `R.execution_id` |
| `A` | One pipeline attempt: task_id × tier × attempt number |

## Fields (carried on `R.configuration`)

- `tier`: 1 | 2 | 3 (no fourth tier)
- `task_id`: the work item this attempt belongs to
- Tier ref (closed mapping): tier 3 → `unit_id`, tier 2 → `bundle_id`,
  tier 1 → `kit_id`
- `attempt`: 1-based attempt number of `A`
- `pipeline_action`: `"attempt"` (the write path marker)
- Optional: `correction_of`: `_seq` of the earlier record this attempt
  corrects

Envelope payload = the full `R` (including `_seq`/`_prev_hash`/`_record_hash`),
so `E` seals the chain position too, not just the content.

## Guarantees

- **G1 — single write path.** Every pipeline action is recorded through
  `ledger.record()`. Unidentified executions (empty `source_id`,
  empty `request_hash`, output without `input_ref`) are rejected at
  ingest and chain nothing (`UnidentifiedExecutionError`).
- **G2 — sealed receipts.** `ledger.record()` emits exactly one `E` per `R`
  via `envelope.wrap`; the chain is verified by `envelope.verify_chain`
  (chain linkage + sig + payload/seal binding). Tampering with a payload,
  a seal, or the `prev_hash` linkage MUST raise `EnvelopeError`.
- **G3 — refs carried.** Every attempt record carries `tier` and the
  tier-appropriate ref. A tier-3 attempt without `unit_id` (etc.) is a
  contract violation.
- **G4 — corrections append, never edit.** A correction is a NEW record
  (`correction_of` → earlier `_seq`); the original record's bytes and
  `_record_hash` are unchanged, and the chain still verifies. No rewrite,
  no delete, no amend — the ledger is append-only.

## Failure semantics

If any pin fails, the pipeline stops: test failure blocks the pipeline
(PIPE-008 rule). The ledger and envelope modules are never modified to
make the test pass — the test verifies the KEEP state of the tree.
