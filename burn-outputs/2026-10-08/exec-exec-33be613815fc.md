# Burn execution exec-33be613815fc

- ts: 2026-10-08T20:43:54Z
- lane: nvidia
- task_id: task-7fb7c52e618e
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for required_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1ca838accb22c452
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15390
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-33be613815fc"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-33be613815fc.txt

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
        assert!(required_fields("unknown").is_empty());
    }

    #[test]
    fn test_known_kind_not_empty() {
        for kind in &["constitution", "contracts", "decisions", "supersessions"] {
            assert!(!required_fields(kind).is_empty(), "kind {} should have required fields", kind);
        }
    }

    #[test]
    fn test_adversarial_empty_string_input() {
        assert_eq!(required_fields(""), &[]);
    }
}
