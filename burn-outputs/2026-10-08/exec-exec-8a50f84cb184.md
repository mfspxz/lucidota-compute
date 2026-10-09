# Burn execution exec-8a50f84cb184

- ts: 2026-10-08T20:34:17Z
- lane: nvidia
- task_id: task-19f6d814214e
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for allowed_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 14c31d0a58676d6b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18092
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8a50f84cb184"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8a50f84cb184.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_allowed_fields {
    use crate::allowed_fields;

    #[test]
    fn test_constitution_allowed_fields() {
        let allowed = allowed_fields("constitution");
        assert_eq!(
            allowed,
            &[
                "kind", "id", "statement", "scope", "authority", "enforcement_point",
                "violation_behavior", "evidence_method", "severity", "status",
                "rationale", "rfc_ref", "supersedes",
            ]
        );
    }

    #[test]
    fn test_contracts_allowed_fields() {
        let allowed = allowed_fields("contracts");
        assert_eq!(
            allowed,
            &[
                "kind", "id", "subject", "text", "inputs", "outputs", "errors",
                "authorization", "side_effects", "determinism", "version",
                "evidence_requirements", "constitution", "decisions", "status",
            ]
        );
    }

    #[test]
    fn test_unknown_kind_returns_empty() {
        let allowed = allowed_fields("foobar");
        assert!(allowed.is_empty());
    }

    #[test]
    fn test_case_sensitivity_returns_empty() {
        let allowed = allowed_fields("Constitution");
        assert!(allowed.is_empty());
    }

    #[test]
    fn test_whitespace_surrounding_returns_empty() {
        let allowed = allowed_fields(" constitution ");
        assert!(allowed.is_empty());
    }

    #[test]
    fn test_adversarial_long_and_unicode_input() {
        let long = "a".repeat(10_000);
        let allowed = allowed_fields(&long);
        assert!(allowed.is_empty());

        let uni = "☃constitution☃";
        let allowed = allowed_fields(uni);
        assert!(allowed.is_empty());
    }
}
```
