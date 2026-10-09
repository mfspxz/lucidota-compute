# Burn execution exec-326d834b212a

- ts: 2026-10-08T21:00:12Z
- lane: nvidia
- task_id: task-a9e6aef3bfde
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for required_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6b46491aad02306e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14094
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-326d834b212a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-326d834b212a.txt

## Output excerpt

#[cfg(test)]
mod tests_required_fields {
    use super::required_fields;

    #[test]
    fn test_constitution_required_fields() {
        let fields = required_fields("constitution");
        assert_eq!(fields, &[
            "id", "statement", "scope", "authority", "enforcement_point",
            "violation_behavior", "evidence_method", "severity", "status",
        ]);
    }

    #[test]
    fn test_contracts_required_fields() {
        let fields = required_fields("contracts");
        assert_eq!(fields, &[
            "id", "subject", "text", "inputs", "outputs", "errors",
            "authorization", "side_effects", "determinism", "version",
            "evidence_requirements", "status",
        ]);
    }

    #[test]
    fn test_decisions_required_fields() {
        let fields = required_fields("decisions");
        assert_eq!(fields, &[
            "id", "question", "decision", "alternatives", "reason",
            "evidence", "status",
        ]);
    }

    #[test]
    fn test_unknown_kind_returns_empty() {
        let fields = required_fields("unknown");
        assert!(fields.is_empty());
    }

    #[test]
    fn test_empty_string_returns_empty() {
        let fields = required_fields("");
        assert!(fields.is_empty());
    }

    #[test]
    fn test_adversarial_unicode_and_long_input() {
        let weird = std::iter::repeat('a')
            .take(10_000)
            .collect::<String>()
            + "\u{0}🚀🧩";
        let fields = required_fields(&weird);
        assert!(fields.is_empty(), "unknown kind should yield empty slice");
    }
}
