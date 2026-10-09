# Burn execution exec-5898d6fa855f

- ts: 2026-10-08T20:21:30Z
- lane: nvidia
- task_id: task-19c13465c501
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for required_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a807b65596e9960d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26490
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5898d6fa855f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5898d6fa855f.txt

## Output excerpt

#[cfg(test)]
mod tests_required_fields {
    use super::required_fields;

    #[test]
    fn test_constitution_required_fields() {
        let expected = [
            "id", "statement", "scope", "authority", "enforcement_point",
            "violation_behavior", "evidence_method", "severity", "status",
        ];
        assert_eq!(required_fields("constitution"), &expected);
    }

    #[test]
    fn test_contracts_required_fields() {
        let expected = [
            "id", "subject", "text", "inputs", "outputs", "errors",
            "authorization", "side_effects", "determinism", "version",
            "evidence_requirements", "status",
        ];
        assert_eq!(required_fields("contracts"), &expected);
    }

    #[test]
    fn test_decisions_required_fields() {
        let expected = [
            "id", "question", "decision", "alternatives", "reason",
            "evidence", "status",
        ];
        assert_eq!(required_fields("decisions"), &expected);
    }

    #[test]
    fn test_supersessions_required_fields() {
        let expected = ["from", "to", "reason"];
        assert_eq!(required_fields("supersessions"), &expected);
    }

    #[test]
    fn test_unknown_kind_returns_empty() {
        assert_eq!(required_fields("unknown"), &[]);
    }

    #[test]
    fn test_adversarial_input() {
        // empty string
        assert_eq!(required_fields(""), &[]);
        // very long string
        let long = std::iter::repeat('a').take(10_000).collect::<String>();
        assert_eq!(required_fields(&long), &[]);
        // unicode / emoji string
        assert_eq!(required_fields("⚖️🧾"), &[]);
    }
}
