# Lane 2/8 causal receipt — Court invented proof-ledger receipt hole
Date: 2026-12-29T11:44Z · Prior verdict: ESTABLISHED (hole real)

## Cause
`court._build_pl_receipt_index()` checked only `prev_hash` linkage, never
recomputed a record hash. An invented PL record
`{"claim_id":"invented","hash":"totally-made-up","prev_hash":"GENESIS"}`
therefore bound every gate.

## Reproduction (isolated claims/PL, canon fixture)
- Pre-fix (`git show HEAD:court.py`): invented receipt → `ESTABLISHED / GATE_COMPLETE`
- Post-fix (working tree): same input → `UNKNOWN / RUNNING_ADVERSARIAL_GATE`, complete=False

## Fix — canonical PL hash spec, recovered not invented
PL Canonical JSON v1 exactly as `proof-ledger/rs/src/canon.rs`
(`canonical()`/`hash_record()`) + `ledger.rs verify_chain()` (read 2026-12-29):
`hash = sha256_hex(canonical_json(record without "hash"))`; UTF-8, keys
sorted recursively, compact separators, raw non-ASCII, integers only,
i64 range, top-level object; first `prev_hash == "GENESIS"`, then linkage.
Court hardening beyond reference parser: duplicate keys (incl. nested)
rejected at parse (canon.rs leaves this to parse sites); lone surrogates,
floats, >i64, pathological nesting (depth 800/5000 — RecursionError crash
found in lane-2 verification, fixed to fail closed) all → no index → UNKNOWN.
Spec pinned in code as `court.PL_CANONICAL_SPEC`; `canonical_pl_bytes()` /
`pl_record_hash()` are the single producer+verifier implementation.
Any bad record poisons the whole index (fail closed, as PL verify_chain).

## Verification
- `python3 court_pl_forgery_tests.py` → 39/39 PASS (spec pin, canonical
  chain ESTABLISHED, key-order shuffle, DISPROVEN/NOT_ESTABLISHED preserved,
  invented string/64-hex/tail, 6 mutations, shuffle/replay, dup-key/float/
  >i64/non-GENESIS/non-object/missing-hash/deep-nest/surrogate, missing PL/
  evidence, cache same-size tamper, real ledger read-only)
- Real PL: 108/108 records verify under spec, 106 indexed receipts
  (2 records carry no claim_id/id)
- `python3 court_identity_tests.py` → 36/36 PASS (no regression)
- sha256 court.py `2e66bf37c75245ab488927ba58f7b070eeb6fe23c33755677ea8466d21893433`
- sha256 court_pl_forgery_tests.py `e297de9474d82aed06ba978051f905804fd6c7724311878c9c7b46690c5afa59`

## Residual limit (UNKNOWN/HOLD, not claimed)
Canonical hash = self-consistency + tamper-evidence vs an anchored head,
NOT a signature. Anyone who can append to the PL file can mint a canonical
record. Authorship needs signed checkpoints / append authority.

## State
Uncommitted in shared tree: `M court.py`, `?? court_pl_forgery_tests.py`,
this receipt. court.py diff also carries other lanes' fixes (claim-refile
identity, canon fallback, GATE_COMPLETE) — do not sweep-commit as lane 2.
