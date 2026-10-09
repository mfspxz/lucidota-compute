# Burn execution exec-22356880ad0e

- ts: 2026-10-08T21:11:39Z
- lane: gemini
- task_id: task-f0ca9eb7dcab
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: a77f77f7ccb3020c
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 11631
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-22356880ad0e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-22356880ad0e.txt

## Output excerpt

/// # Audit Module
///
/// The audit pipeline validates receipt‑envelopes against a set of deterministic
/// levels that can be combined by configuration flags.
///
/// ## Levels
/// * **integrity** – checks JSON validity, schema compliance, hash‑chain
///   correctness and that all mandatory fields exist.
/// * **semantics** – verifies no orphaned entries, immutable claims, proper
///   dimensions, actors, and timestamp ordering through `model::fold`.  
/// * **evidence**, **freshness**, **reprobe** and **full** are not implemented
///   here but are defined for future extensions.
///
/// The module exports:
///
/// * `FRESHNESS_WINDOW_SECS`: 24 h window for `observed_at` versus
///   `recorded_at`.  
/// *
