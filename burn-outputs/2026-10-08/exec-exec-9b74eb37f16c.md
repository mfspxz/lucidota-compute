# Burn execution exec-9b74eb37f16c

- ts: 2026-10-08T20:13:39Z
- lane: nvidia
- task_id: task-490e6aab85e3
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for required_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7dc3b5ca2d157243
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15364
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9b74eb37f16c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9b74eb37f16c.txt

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
    fn test_supersessions_required_fields() {
        let expected = &["from", "to", "reason"];
        assert_eq!(required_fields("supersessions"), expected);
    }

    #[test]
    fn test_unknown_kind_returns_empty() {
        assert_eq!(required_fields("unknown_kind"), &[] as &[&str]);
    }

    #[test]
    fn test_adversarial_input_with_unicode() {
        let weird = "🚀💣👾";
        assert_eq!(required_fields(weird), &[] as &[&str]);
    }
}
