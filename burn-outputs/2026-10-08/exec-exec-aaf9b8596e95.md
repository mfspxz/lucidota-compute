# Burn execution exec-aaf9b8596e95

- ts: 2026-10-08T21:06:46Z
- lane: nvidia
- task_id: task-9a48eff579ca
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for required_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2facbcf157aeee6e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15069
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-aaf9b8596e95"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-aaf9b8596e95.txt

## Output excerpt

#[cfg(test)]
mod tests_required_fields {
    use super::required_fields;

    #[test]
    fn test_constitution_required_fields() {
        let expected = &[
            "id", "statement", "scope", "authority", "enforcement_point",
            "violation_behavior", "evidence_method", "severity", "status",
        ];
        assert_eq!(required_fields("constitution"), expected);
    }

    #[test]
    fn test_contracts_required_fields() {
        let expected = &[
            "id", "subject", "text", "inputs", "outputs", "errors",
            "authorization", "side_effects", "determinism", "version",
            "evidence_requirements", "status",
        ];
        assert_eq!(required_fields("contracts"), expected);
    }

    #[test]
    fn test_decisions_required_fields() {
        let expected = &[
            "id", "question", "decision", "alternatives", "reason",
            "evidence", "status",
        ];
        assert_eq!(required_fields("decisions"), expected);
    }

    #[test]
    fn test_unknown_kind_returns_empty() {
        assert!(required_fields("foobar").is_empty());
    }

    #[test]
    fn test_required_fields_does_not_panic_on_whitespace() {
        assert!(required_fields(" constitution ").is_empty());
        assert!(required_fields("\tcontracts\n").is_empty());
    }

    #[test]
    fn test_adversarial_long_and_unicode_input() {
        let long = std::iter::repeat('a').take(10_000).collect::<String>();
        assert!(required_fields(&long).is_empty());
        let unicode = "constitution\u{0301}";
        assert!(required_fields(&unicode).is_empty());
    }
}
