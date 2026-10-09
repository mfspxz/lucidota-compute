# Burn execution exec-2bd73af63fa3

- ts: 2026-10-08T20:40:35Z
- lane: nvidia
- task_id: task-610851078df6
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for required_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: eb85c2fee55dd660
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 9796
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2bd73af63fa3"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2bd73af63fa3.txt

## Output excerpt

#[cfg(test)]
mod tests_required_fields {
    use super::required_fields;

    #[test]
    fn test_constitution_required_fields() {
        let fields = required_fields("constitution");
        assert_eq!(
            fields,
            &[
                "id", "statement", "scope", "authority", "enforcement_point",
                "violation_behavior", "evidence_method", "severity", "status",
            ]
        );
    }

    #[test]
    fn test_contracts_required_fields() {
        let fields = required_fields("contracts");
        assert_eq!(
            fields,
            &[
                "id", "subject", "text", "inputs", "outputs", "errors",
                "authorization", "side_effects", "determinism", "version",
                "evidence_requirements", "status",
            ]
        );
    }

    #[test]
    fn test_decisions_required_fields() {
        let fields = required_fields("decisions");
        assert_eq!(
            fields,
            &[
                "id", "question", "decision", "alternatives", "reason",
                "evidence", "status",
            ]
        );
    }

    #[test]
    fn test_unknown_kind_returns_empty() {
        let fields = required_fields("unknown");
        assert!(fields.is_empty());
    }

    #[test]
    fn test_empty_string_kind_returns_empty() {
        let fields = required_fields("");
        assert!(fields.is_empty());
    }

    #[test]
    fn test_adversarial_long_input() {
        let long_kind = std::iter::repeat('a').take(10_000).collect::<String>();
        let fields = required_fields(&long_kind);
        assert!(fields.is_empty(), "function should not panic on huge input");
    }
}
