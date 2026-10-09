# Burn execution exec-b749f29a661d

- ts: 2026-10-08T20:41:09Z
- lane: nvidia
- task_id: task-cc8ec36d633b
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for allowed_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b93e238144c37594
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 42023
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b749f29a661d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b749f29a661d.txt

## Output excerpt

#[cfg(test)]
mod tests_allowed_fields {
    use super::allowed_fields;

    #[test]
    fn test_constitution_fields() {
        let fields = allowed_fields("constitution");
        assert_eq!(fields, &[
            "kind", "id", "statement", "scope", "authority", "enforcement_point",
            "violation_behavior", "evidence_method", "severity", "status",
            "rationale", "rfc_ref", "supersedes",
        ]);
    }

    #[test]
    fn test_contracts_fields() {
        let fields = allowed_fields("contracts");
        assert_eq!(fields, &[
            "kind", "id", "subject", "text", "inputs", "outputs", "errors",
            "authorization", "side_effects", "determinism", "version",
            "evidence_requirements", "constitution", "decisions", "status",
        ]);
    }

    #[test]
    fn test_unknown_kind_returns_empty() {
        let fields = allowed_fields("unknown");
        assert!(fields.is_empty());
    }

    #[test]
    fn test_constitution_does_not_contain_extra() {
        let fields = allowed_fields("constitution");
        assert!(!fields.contains(&"extra"));
    }

    #[test]
    fn test_contracts_does_not_contain_extra() {
        let fields = allowed_fields("contracts");
        assert!(!fields.contains(&"extra"));
    }

    #[test]
    fn test_adversarial_input() {
        // Extremely long string
        let long = "a".repeat(10_000);
        assert!(allowed_fields(&long).is_empty());
        // Whitespace-padded kind
        assert!(allowed_fields(" constitution ").is_empty());
        // Unicode with combining mark
        let weird = "constitution\u{0301}";
        assert!(allowed_fields(&weird).is_empty());
    }
}
