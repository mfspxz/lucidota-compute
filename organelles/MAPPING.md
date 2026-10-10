# compute — organelle mapping decisions

Free-compute fabric repo (`~/workspace/compute`): pipeline, dispatch,
registry, burn, ledger, envelope, court, router, governor, integrity,
recovery, merge, verifier, provider adapters. This is the repo the task
singled out: "decompose its REAL stages, not one facade."

## What was wrong before

The prior wave-5 pass created 14 manifests sharing ONE codon `co` — a host
registry cannot distinguish 14 organelles with one identity — and dispatched
every op by spawning scripts with CLI flags, but the repo-root modules are
LIBRARIES (no argparse in dispatch/registry/ledger/court/router/governor);
every one of those dispatches would have failed. Both fixed here: distinct
codons per unit, and a `call`-mode adapter that imports the module and calls
the real function (pymod for the pipeline driver, subprocess only for
merge.py which genuinely has a CLI).

## Capability units found

| Unit | Source | Organelle ops | Decision |
|---|---|---|---|
| compute-pipeline (`cp`) | `pipeline/driver.py` | `dry_run`, `shadow_run`, `live_run` | **Bespoke.** The batch-compile pipeline driver: parse → partition → assign → schedule → dispatch → tier checks → receipts. No ref organelle runs a DAG pipeline. (`live_run` = ExternalEffect, capability-gated.) |
| compute-dispatch (`cd`) | `dispatch.py` | `create_dispatch`, `complete_dispatch`, `reconcile` | **Bespoke.** Supervised dispatch: DispatchRecord state machine (dispatched→executing→completed\|failed\|expired), artifact hashing on completion, falsification filing on expiry. |
| compute-registry (`cr`) | `registry.py` | `register`, `list`, `feasible` | **Bespoke.** Sealed provider registry + hard-constraint filtering (spec 16: feasibility BEFORE optimization). Keyed like kv, but the contract is capability-record lifecycle + sealed-file integrity — not `ref-kv-store` put/get. |
| compute-burn (`cb`) | `burn.py` | `cycle`, `status` | **Bespoke.** Burn engine: `cycle` runs one bounded pipeline cycle (`run_pipeline_cycle`); `status` reads `burn.STATUS.json`. The long-running engine loop itself is NOT an op (it's a supervised daemon watched by `burn.STOP`; see exclusions). Token-bucket pacing per provider lane. |
| compute-ledger (`cl`) | `ledger.py` | `record`, `verify_envelopes` | **Adopt `ref-ledger-append` (`la`) for `record`.** The universal append-only execution ledger IS ledger-append (canonical-JSON-line append, identity gate at ingest, envelope emission). The Python module is the Tier-B implementation of that contract. `verify_envelopes` is bespoke (two-tier strictness: chain linkage uniform, sig auth for signed envelopes, integrity-only for unsigned). |
| compute-envelope (`ce`) | `envelope.py` | `wrap`, `verify`, `verify_chain` | **Bespoke.** lucidota-receipt/1 envelope (fixed fields, canonical JSON, HMAC-SHA256 authority sig, GENESIS-anchored prev_hash chain). Uses sha256-sealing internally, but the contract is the receipt-envelope protocol — not the generic `ref-hash-seal` primitive. |
| compute-court (`cc`) | `court.py` | `derive_status`, `request_completion_review` | **Bespoke.** The constitutional DONE gate: trinary verdicts (ESTABLISHED\|NOT_ESTABLISHED\|DISPROVEN\|UNKNOWN) derived from evidence; no mark_done exists anywhere. |
| compute-router (`co`) | `router.py` | `decide` | **Bespoke.** Deterministic policy engine: DECISION = F(task, registry, resources, policy, evidence, queue, time); lexicographic ranking; no randomness, no LLM judgment. |
| compute-governor (`cg`) | `governor.py` | `govern`, `audit` | **Bespoke.** Allocation enforcement: proposer preference is advisory, never a bypass; reason-coded rejections; self-audit for under/over-delegation. |
| compute-integrity (`ci`) | `integrity.py` | `seal`, `verify_seal` | **Adopt `ref-hash-seal` (`hs`).** File sealing IS hash-sealing: `seal(path)` writes `<path>.sha256` + `<path>.seal.json` manifest (chain head + record count for chained logs); `verify_seal` checks. The Python impl is the file-oriented Tier-B form of the seal/verify contract. |
| compute-recovery (`cv`) | `recovery.py` | `recover_chained_log`, `recover_dispatches` | **Bespoke.** Crash-recovery procedures: torn-write repair for hash-chained JSONL (longest chain-verifying prefix), deterministic repair for every detectably-invalid state. No ref organelle does repair. |
| compute-merge (`cm`) | `merge.py` | `check`, `merge`, `owners` | **Bespoke.** Test-gated git merge pipeline (gates G1 naming … G7 freshness); merges NOTHING unless every gate passes. |
| compute-verifier (`cf`) | `independent_verifier.py` | `verify_claim` | **Bespoke.** Independent re-derivation of the 11 gate requirements (never imports court for judgment). Runs the suites + gates, returns a verdict report. |
| compute-adapters (`ca`) | `adapters/` | `execute` | **Adopt `ref-model-call` (`mc`).** Provider adapters (ai_router, gemini, nvidia, litebox, subprocess) ARE model-call endpoints: `execute(envelope-ish kwargs) → result` with measured (never declared) capabilities. One op with an `adapter` selector; the Python modules are the Tier-B implementations. |

## Reference-organelle check

Adopted (3): `ref-ledger-append` → compute-ledger.record; `ref-hash-seal` →
compute-integrity.seal/verify_seal; `ref-model-call` → compute-adapters.execute.
In each case the unit GENUINELY IS the reference capability; the Python code
is the Tier-B surface implementation, and the MAPPING records the adoption
instead of reinventing.

Considered and rejected: `ref-kv-store` (registry resembles it but the
contract is sealed capability-record lifecycle); `ref-notify`, `ref-time-oracle`,
`ref-geo-point`, `ref-json-validate`, `ref-text-transform`,
`ref-http-fetch`, `ref-scrape-extract`, `ref-file-cas` — no overlap.

## Deliberate exclusions

- `bench_router.py`, `boundary_tests_gen.py`, `gemini_gate_review.py`,
  `canon_court_e2e.py`: dev/CI harnesses (benchmark, test-gen, gate review,
  e2e driver) — not consumer capabilities (ledger-graph bench precedent).
- `shadow_trial*.py`, `probe_*.py`: one-shot research/experiment scripts.
- `warroom.py`: war-room prompt packer for Ultra calls (operator prompt
  tooling, scarce-compute protocol §7).
- `burn.py::main`: the long-running engine loop — a supervised daemon (owns
  its SIGTERM handling, `burn.STOP` file), not a synchronous op. Exposed
  surface is `cycle` + `status`.
- `contracts.py`, `errors.py`: support libraries (dataclasses, error types) —
  imported by units, not independently callable.
- `queue.py`: internal queue library (check: no standalone CLI).
- `pipeline/` test files (`*_test.py`, `ph_cycle*`): the pipeline's own
  harness (hundreds of files) — covered by "existing tests stay green",
  not organelles.

## Execution facts

- Valence: `decide`/`derive_status`/`feasible` are deterministic → Proven
  where the function is pure (router.decide, registry.feasible); the units
  stay Candidate overall (stateful files, network-touching adapters).
  compute-adapters is Candidate (external provider calls).
- Adapter modes: `call` (import module, call function, mechanical dataclass
  coercion for Execution/ComputeSource/TaskFeatures/RoutingDecision),
  `pymod` (pipeline driver module invocation), `subproc` (merge.py CLI).
- `live_run`, `execute` (adapters), `merge`, `register` are Write/ExternalEffect
  and capability-gated. Secret values never appear: `$PL_SIG_KEY` is read by
  envelope.py at call time, never logged.
- kill: in-process calls are bounded by wall-time; suspend drains, kill =
  SIGTERM, final receipt from the adapter (suspend-first per fabric law).
