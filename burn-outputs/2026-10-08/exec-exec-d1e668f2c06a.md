# Burn execution exec-d1e668f2c06a

- ts: 2026-10-08T20:21:25Z
- lane: nvidia
- task_id: task-13df51a583d4
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for allowed_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9c808f3841b920a4
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20338
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d1e668f2c06a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d1e668f2c06a.txt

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
    fn test_unknown_kind_returns_empty() {
        assert!(allowed_fields("unknown").is_empty());
    }

    #[test]
    fn test_empty_string_returns_empty() {
        assert!(allowed_fields("").is_empty());
    }

    #[test]
    fn test_whitespace_kind_returns_empty() {
        assert!(allowed_fields("   ").is_empty());
    }

    #[test]
    fn test_adversarial_random_inputs_no_panic() {
        use std::panic::catch_unwind;
        let inputs = [
            "",
            "constitution",
            "contracts",
            "decisions",
            "supersessions",
            "unknown",
            "CONSTITUTION",
            "cOnStItUtIoN",
            "constitution with spaces",
            "🦀",
            "🦀🦀🦀",
        ];
        for &input in &inputs {
            let result = catch_unwind(|| {
                allowed_fields(input);
            });
            assert!(result.is_ok(), "allowed_fields panicked on input {:?}", input);
        }
    }
}
