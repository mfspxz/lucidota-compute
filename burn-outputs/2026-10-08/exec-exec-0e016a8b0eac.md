# Burn execution exec-0e016a8b0eac

- ts: 2026-10-08T20:24:27Z
- lane: nvidia
- task_id: task-2a6e2995190c
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for allowed_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1225901d2078a10e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 8670
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0e016a8b0eac"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0e016a8b0eac.txt

## Output excerpt

#[cfg(test)]
mod tests_allowed_fields {
    use super::allowed_fields;

    #[test]
    fn test_constitution_allowed_fields() {
        let expected = &[
            "kind", "id", "statement", "scope", "authority", "enforcement_point",
            "violation_behavior", "evidence_method", "severity", "status",
            "rationale", "rfc_ref", "supersedes",
        ];
        assert_eq!(allowed_fields("constitution"), expected);
    }

    #[test]
    fn test_contracts_allowed_fields() {
        let expected = &[
            "kind", "id", "subject", "text", "inputs", "outputs", "errors",
            "authorization", "side_effects", "determinism", "version",
            "evidence_requirements", "constitution", "decisions", "status",
        ];
        assert_eq!(allowed_fields("contracts"), expected);
    }

    #[test]
    fn test_boundary_unknown_kind_returns_empty() {
        assert!(allowed_fields("unknown_kind").is_empty());
    }

    #[test]
    fn test_error_path_empty_string_returns_empty() {
        assert!(allowed_fields("").is_empty());
    }

    #[test]
    fn test_error_path_whitespace_kind_returns_empty() {
        assert!(allowed_fields("   ").is_empty());
    }

    #[test]
    fn test_adversarial_long_input_does_not_panic() {
        let long = "a".repeat(10_000);
        let result = allowed_fields(&long);
        assert!(result.is_empty());
    }
}
