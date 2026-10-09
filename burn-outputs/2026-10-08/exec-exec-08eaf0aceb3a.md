# Burn execution exec-08eaf0aceb3a

- ts: 2026-10-08T20:56:54Z
- lane: nvidia
- task_id: task-aa261c0450ce
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for required_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 501e74fd8828f5d1
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13905
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-08eaf0aceb3a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-08eaf0aceb3a.txt

## Output excerpt

#[cfg(test)]
mod tests_required_fields {
    use super::required_fields;

    #[test]
    fn test_required_fields_constitution() {
        let fields = required_fields("constitution");
        let expected = &[
            "id", "statement", "scope", "authority", "enforcement_point",
            "violation_behavior", "evidence_method", "severity", "status",
        ];
        assert_eq!(fields, expected);
    }

    #[test]
    fn test_required_fields_contracts() {
        let fields = required_fields("contracts");
        let expected = &[
            "id", "subject", "text", "inputs", "outputs", "errors",
            "authorization", "side_effects", "determinism", "version",
            "evidence_requirements", "status",
        ];
        assert_eq!(fields, expected);
    }

    #[test]
    fn test_required_fields_decisions() {
        let fields = required_fields("decisions");
        let expected = &[
            "id", "question", "decision", "alternatives", "reason",
            "evidence", "status",
        ];
        assert_eq!(fields, expected);
    }

    #[test]
    fn test_required_fields_empty_string() {
        let fields = required_fields("");
        assert!(fields.is_empty());
    }

    #[test]
    fn test_required_fields_unknown_kind() {
        let fields = required_fields("nonexistent");
        assert!(fields.is_empty());
    }

    #[test]
    fn test_required_fields_adversarial_long_input() {
        let long = std::iter::repeat('a').take(10_000).collect::<String>();
        let fields = required_fields(&long);
        assert!(fields.is_empty());
    }
}
