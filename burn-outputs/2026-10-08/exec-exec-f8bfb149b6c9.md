# Burn execution exec-f8bfb149b6c9

- ts: 2026-10-08T21:10:02Z
- lane: nvidia
- task_id: task-93b3f626648c
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for allowed_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: dafeb36eebe10484
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13039
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f8bfb149b6c9"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f8bfb149b6c9.txt

## Output excerpt

#[cfg(test)]
mod tests_allowed_fields {
    use super::allowed_fields;

    #[test]
    fn test_constitution_allowed_fields() {
        let allowed = allowed_fields("constitution");
        let expected = &[
            "kind", "id", "statement", "scope", "authority", "enforcement_point",
            "violation_behavior", "evidence_method", "severity", "status",
            "rationale", "rfc_ref", "supersedes",
        ];
        assert_eq!(allowed, expected);
    }

    #[test]
    fn test_contracts_allowed_fields() {
        let allowed = allowed_fields("contracts");
        let expected = &[
            "kind", "id", "subject", "text", "inputs", "outputs", "errors",
            "authorization", "side_effects", "determinism", "version",
            "evidence_requirements", "constitution", "decisions", "status",
        ];
        assert_eq!(allowed, expected);
    }

    #[test]
    fn test_unknown_kind_returns_empty() {
        let allowed = allowed_fields("unknown_kind");
        assert!(allowed.is_empty());
    }

    #[test]
    fn test_allowed_fields_no_extra_spaces() {
        let allowed = allowed_fields("decisions");
        assert!(!allowed.iter().any(|&s| s.is_empty()));
        assert_eq!(allowed.len(), 11);
    }

    #[test]
    fn test_allowed_fields_adversarial_long_input() {
        let long_kind = "a".repeat(10_000);
        let allowed = allowed_fields(&long_kind);
        assert!(allowed.is_empty());
    }

    #[test]
    fn test_allowed_fields_adversarial_unicode() {
        let weird_kind = "🚀🧠✨";
        let allowed = allowed_fields(weird_kind);
        assert!(allowed.is_empty());
    }
}
