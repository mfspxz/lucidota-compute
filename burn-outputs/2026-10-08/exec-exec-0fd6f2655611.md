# Burn execution exec-0fd6f2655611

- ts: 2026-10-08T20:37:23Z
- lane: nvidia
- task_id: task-f7bb4f96893b
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for required_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4e779107e3b63ad5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11366
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0fd6f2655611"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0fd6f2655611.txt

## Output excerpt

#[cfg(test)]
mod tests_required_fields {
    use super::required_fields;

    #[test]
    fn test_constitution_required_fields() {
        let fields = required_fields("constitution");
        assert_eq!(fields, &[
            "id", "statement", "scope", "authority", "enforcement_point",
            "violation_behavior", "evidence_method", "severity", "status",
        ]);
    }

    #[test]
    fn test_contracts_required_fields() {
        let fields = required_fields("contracts");
        assert_eq!(fields, &[
            "id", "subject", "text", "inputs", "outputs", "errors",
            "authorization", "side_effects", "determinism", "version",
            "evidence_requirements", "status",
        ]);
    }

    #[test]
    fn test_boundary_unknown_kind_returns_empty() {
        let fields = required_fields("unknown");
        assert!(fields.is_empty());
    }

    #[test]
    fn test_error_path_empty_string() {
        let fields = required_fields("");
        assert!(fields.is_empty());
    }

    #[test]
    fn test_error_path_non_ascii_unicode() {
        let fields = required_fields("😀");
        assert!(fields.is_empty());
    }

    #[test]
    fn test_adversarial_long_input() {
        let long = "a".repeat(10_000);
        let fields = required_fields(&long);
        assert!(fields.is_empty());
    }
}
