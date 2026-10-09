# Burn execution exec-9a93a8feec04

- ts: 2026-10-08T20:30:54Z
- lane: nvidia
- task_id: task-0bafb5d03387
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for required_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4427ab5d615699ff
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 10954
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9a93a8feec04"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9a93a8feec04.txt

## Output excerpt

#[cfg(test)]
mod tests_required_fields {
    use super::*;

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
    fn test_supersessions_required_fields() {
        let fields = required_fields("supersessions");
        assert_eq!(fields, &["from", "to", "reason"]);
    }

    #[test]
    fn test_unknown_kind_returns_empty() {
        assert_eq!(required_fields("unknown"), &[] as &[&str]);
    }

    #[test]
    fn test_adversarial_whitespace_kind_returns_empty() {
        assert_eq!(required_fields(" constitution "), &[] as &[&str]);
        assert_eq!(required_fields("constitution\n"), &[] as &[&str]);
    }
}
