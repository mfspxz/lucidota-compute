# Burn execution exec-f2e27a521b3c

- ts: 2026-10-08T20:13:36Z
- lane: nvidia
- task_id: task-a22218bbf192
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for allowed_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8a02a0cb84c6c3c2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11215
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f2e27a521b3c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f2e27a521b3c.txt

## Output excerpt

#[cfg(test)]
mod tests_allowed_fields {
    use super::allowed_fields;

    #[test]
    fn test_constitution_happy_path() {
        let fields = allowed_fields("constitution");
        assert!(!fields.is_empty());
        assert!(fields.contains(&"kind"));
        assert!(fields.contains(&"statement"));
        assert_eq!(fields.len(), 13);
    }

    #[test]
    fn test_contracts_happy_path() {
        let fields = allowed_fields("contracts");
        assert!(!fields.is_empty());
        assert!(fields.contains(&"kind"));
        assert!(fields.contains(&"text"));
        assert_eq!(fields.len(), 14);
    }

    #[test]
    fn test_unknown_kind_boundary() {
        let fields = allowed_fields("unknown_kind");
        assert!(fields.is_empty());
    }

    #[test]
    fn test_empty_string_error_path() {
        let fields = allowed_fields("");
        assert!(fields.is_empty());
    }

    #[test]
    fn test_case_mismatch_error_path() {
        let fields = allowed_fields("Constitution"); // wrong case
        assert!(fields.is_empty());
    }

    #[test]
    fn test_adversarial_long_input() {
        // Construct a very large, potentially hostile string.
        let huge: String = std::iter::repeat('z').take(10_000_000).collect();
        let fields = allowed_fields(&huge);
        assert!(fields.is_empty(), "function should not panic on huge input");
    }
}
