# Burn execution exec-da09ea7e9969

- ts: 2026-10-08T20:53:30Z
- lane: nvidia
- task_id: task-0816ed5a63aa
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for required_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e6c5a8f0c3841534
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 8719
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-da09ea7e9969"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-da09ea7e9969.txt

## Output excerpt

#[cfg(test)]
mod tests_required_fields {
    use super::required_fields;

    #[test]
    fn constitution_required_fields() {
        let fields = required_fields("constitution");
        let expected = [
            "id", "statement", "scope", "authority", "enforcement_point",
            "violation_behavior", "evidence_method", "severity", "status",
        ];
        assert_eq!(fields, &expected);
    }

    #[test]
    fn contracts_required_fields() {
        let fields = required_fields("contracts");
        let expected = [
            "id", "subject", "text", "inputs", "outputs", "errors",
            "authorization", "side_effects", "determinism", "version",
            "evidence_requirements", "status",
        ];
        assert_eq!(fields, &expected);
    }

    #[test]
    fn unknown_kind_returns_empty() {
        let fields = required_fields("unknown");
        assert!(fields.is_empty());
    }

    #[test]
    fn empty_string_returns_empty() {
        let fields = required_fields("");
        assert!(fields.is_empty());
    }

    #[test]
    fn whitespace_kind_returns_empty() {
        let fields = required_fields("   ");
        assert!(fields.is_empty());
    }

    #[test]
    fn adversarial_long_unicode_kind() {
        let kind = "🦀".repeat(10_000);
        let fields = required_fields(&kind);
        assert!(fields.is_empty(), "Kind should not match any known variant");
    }
}
