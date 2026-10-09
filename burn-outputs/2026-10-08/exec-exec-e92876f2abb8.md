# Burn execution exec-e92876f2abb8

- ts: 2026-10-08T21:07:14Z
- lane: nvidia
- task_id: task-11f766108d91
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for allowed_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 796cb1946ba0e139
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 38407
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e92876f2abb8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e92876f2abb8.txt

## Output excerpt

#[cfg(test)]
mod tests_allowed_fields {
    use super::allowed_fields;

    #[test]
    fn test_constitution_fields() {
        // CHECK: exact slice match for known kind
        let fields = allowed_fields("constitution");
        assert_eq!(fields, &[
            "kind", "id", "statement", "scope", "authority", "enforcement_point",
            "violation_behavior", "evidence_method", "severity", "status",
            "rationale", "rfc_ref", "supersedes",
        ]);
    }

    #[test]
    fn test_contracts_fields() {
        // CHECK: exact slice match for known kind
        let fields = allowed_fields("contracts");
        assert_eq!(fields, &[
            "kind", "id", "subject", "text", "inputs", "outputs", "errors",
            "authorization", "side_effects", "determinism", "version",
            "evidence_requirements", "constitution", "decisions", "status",
        ]);
    }

    #[test]
    fn test_decisions_fields() {
        // CHECK: exact slice match for known kind
        let fields = allowed_fields("decisions");
        assert_eq!(fields, &[
            "kind", "id", "question", "title", "decision", "alternatives",
            "reason", "evidence", "author", "status", "supersedes",
        ]);
    }

    #[test]
    fn test_supersessions_fields() {
        // CHECK: exact slice match for known kind
        let fields = allowed_fields("supersessions");
        assert_eq!(fields, &["kind", "from", "to", "reason"]);
    }

    #[test]
    fn test_unknown_kind_returns_empty() {
        // CHECK: unknown kind yields empty slice (fail‑closed)
        let fields = allowed_fields("unknown");
        assert!(fields.is_empty());
    }

    #[test]
    fn test_adversarial_long_input() {
        // CHECK: hostile caller with huge string still returns empty slice
        let huge = "x".repeat(1_000_000);
        let fields = allowed_fields(&huge);
        assert!(fields.is_empty());
    }
}
