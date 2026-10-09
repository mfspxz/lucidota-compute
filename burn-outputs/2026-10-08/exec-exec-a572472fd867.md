# Burn execution exec-a572472fd867

- ts: 2026-10-08T20:47:05Z
- lane: nvidia
- task_id: task-7dc7d4b6c4e3
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for required_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0cadfaf8d5550368
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12039
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a572472fd867"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a572472fd867.txt

## Output excerpt

#[cfg(test)]
mod tests_required_fields {
    use super::{required_fields, allowed_fields};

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
    fn test_unknown_kind_returns_empty() {
        assert!(required_fields("nonexistent").is_empty());
    }

    #[test]
    fn test_required_fields_subset_of_allowed_constitution() {
        let kind = "constitution";
        for &field in required_fields(kind) {
            assert!(
                allowed_fields(kind).contains(&field),
                "field '{}' not allowed for {}",
                field,
                kind
            );
        }
    }

    #[test]
    fn test_required_fields_subset_of_allowed_contracts() {
        let kind = "contracts";
        for &field in required_fields(kind) {
            assert!(
                allowed_fields(kind).contains(&field),
                "field '{}' not allowed for {}",
                field,
                kind
            );
        }
    }

    #[test]
    fn test_adversarial_kind_inputs_return_empty() {
        // Various malformed inputs should fall through to the _ => &[] arm.
        let adversarials = [
            "",               // empty
            "  ",             // spaces only
            "constitution ",  // trailing space
            " constitution",  // leading space
            "CONSTITUTION",   // wrong case
            "constitution\0", // embedded null (UTF-8 str cannot contain null, but we test as literal)
            "constitution\u{0}", // same as above using Unicode escape
            "constitution\u{FFFD}", // replacement char
            "🦀constitution🦀", // emojis around
            std::str::from_utf8(&[0xEF, 0xBF, 0xBD]).unwrap(), // invalid UTF-8 replaced? Actually valid but weird
        ];
        for &kind in &adversarials {
            assert!(
                required_fields(kind).is_empty(),
                "adversarial kind {:?} should yield empty required fields",
                kind
            );
        }
    }
}
