# Burn execution exec-9ac9da88640f

- ts: 2026-10-08T21:12:25Z
- lane: gemini
- task_id: task-c6455e95caf2
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 12145a9deefdad55
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 8618
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9ac9da88640f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9ac9da88640f.txt

## Output excerpt

```rust
/// # Audit Module
///
/// Provides deterministic verification of ledger entries in the proof‑ledger.
/// The audit pipeline runs in the *receipt‑envelope* chain: after an
/// envelope is appended to the raw ledger it is passed through this
/// module to produce a `Report` that summarizes failures, warnings and
/// the number of checked entries.
///
/// The audit is divided into five monotonically increasing levels:
/// * **integrity** – checks JSON validity, schema enforcement,
///   hash‑chain verification and the presence of required keys.
/// * **semantics** – folds the entries to detect orphans,
///   immutability violations, invalid dimensions, actors and
///   verification staleness.
/// * **evidence** – ensures that every asserted or better dimension
///   is accompanied by a recorded probing contract.
/// * **freshness** – verifies that `observed_at` sits within the
///   24‑hour window relative to `recorded_at` and that clock‑skew
///   does not exceed 5 minutes.
/// * **reprobe** – re‑executes all verification probes and
///   updates the `stdout_digest` accordingly.
///
/// All checks are deterministic: the same ledger and mode will
