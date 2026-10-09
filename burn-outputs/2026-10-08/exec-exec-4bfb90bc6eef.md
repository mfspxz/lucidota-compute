# Burn execution exec-4bfb90bc6eef

- ts: 2026-10-08T21:16:38Z
- lane: nvidia
- task_id: task-b860f376ad46
- kind: testgen_rs (round 17)
- objective: generate 6 unit tests for required_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d73dc7495df2cc65
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18160
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4bfb90bc6eef"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4bfb90bc6eef.txt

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
    fn test_supersessions_required_fields() {
        let expected = &["from", "to", "reason"];
        assert_eq!(required_fields("supersessions"), expected);
    }

    #[test]
    fn test_unknown_kind_returns_empty() {
        assert_eq!(required_fields("unknown"), &[]);
    }

    #[test]
    fn test_empty_string_kind_returns_empty() {
        assert_eq!(required_fields(""), &[]);
    }

    #[test]
    fn test_adversarial_kind_input() {
        let long_kind = "a".repeat(10_000);
        assert_eq!(required_fields(&long_kind), &[]);
        let weird = "constitution\0";
        assert_eq!(required_fields(weird), &[]);
    }
}
