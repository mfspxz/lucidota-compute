# Burn execution exec-332e3a3ed318

- ts: 2026-10-08T20:50:19Z
- lane: nvidia
- task_id: task-c6450c257617
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for allowed_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d885dc4a3dcfe05f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 10911
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-332e3a3ed318"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-332e3a3ed318.txt

## Output excerpt

#[cfg(test)]
mod tests_allowed_fields {
    use super::allowed_fields;

    #[test]
    fn test_constitution_fields() {
        let fields = allowed_fields("constitution");
        assert_eq!(fields.len(), 13);
        assert!(fields.contains(&"kind"));
        assert!(fields.contains(&"statement"));
    }

    #[test]
    fn test_contracts_fields() {
        let fields = allowed_fields("contracts");
        assert_eq!(fields.len(), 15);
        assert!(fields.contains(&"inputs"));
        assert!(fields.contains(&"outputs"));
    }

    #[test]
    fn test_unknown_kind_returns_empty() {
        let fields = allowed_fields("unknown");
        assert!(fields.is_empty());
    }

    #[test]
    fn test_whitespace_kind_returns_empty() {
        let fields = allowed_fields(" constitution ");
        assert!(fields.is_empty());
    }

    #[test]
    fn test_case_sensitivity() {
        let fields = allowed_fields("CONSTITUTION");
        assert!(fields.is_empty());
    }

    #[test]
    fn test_adversarial_long_input() {
        let long = "a".repeat(10_000);
        let fields = allowed_fields(&long);
        assert!(fields.is_empty());
    }
}
