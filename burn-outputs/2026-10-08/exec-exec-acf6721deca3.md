# Burn execution exec-acf6721deca3

- ts: 2026-10-08T20:37:27Z
- lane: nvidia
- task_id: task-91d4ec03c5c9
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for allowed_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: fb28c701e0d034be
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14372
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-acf6721deca3"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-acf6721deca3.txt

## Output excerpt

#[cfg(test)]
mod tests_allowed_fields {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn test_constitution_fields() {
        let fields = allowed_fields("constitution");
        let expected = &[
            "kind", "id", "statement", "scope", "authority", "enforcement_point",
            "violation_behavior", "evidence_method", "severity", "status",
            "rationale", "rfc_ref", "supersedes",
        ];
        assert_eq!(fields, expected);
    }

    #[test]
    fn test_contracts_fields() {
        let fields = allowed_fields("contracts");
        let expected = &[
            "kind", "id", "subject", "text", "inputs", "outputs", "errors",
            "authorization", "side_effects", "determinism", "version",
            "evidence_requirements", "constitution", "decisions", "status",
        ];
        assert_eq!(fields, expected);
    }

    #[test]
    fn test_boundary_unknown_kind_returns_empty() {
        let fields = allowed_fields("unknown_kind");
        assert!(fields.is_empty());
    }

    #[test]
    fn test_error_path_wrong_kind_tag_in_validate_new() {
        let mut e = Map::new();
        e.insert("kind".to_string(), Value::String("wrong".to_string()));
        for f in allowed_fields("constitution") {
            e.insert(f.to_string(), Value::String("dummy".to_string()));
        }
        let err = validate_new("constitution", &e).unwrap_err();
        assert!(matches!(err, StoreError::Semantic(_)));
    }

    #[test]
    fn test_error_path_unknown_field_rejected() {
        let mut e = Map::new();
        e.insert("kind".to_string(), Value::String("principle".to_string()));
        e.insert("bad_field".to_string(), Value::String("value".to_string()));
        for f in allowed_fields("constitution") {
            e.insert(f.to_string(), Value::String("dummy".to_string()));
        }
        let err = validate_new("constitution", &e).unwrap_err();
        assert!(matches!(err, StoreError::Semantic(_)));
    }

    #[test]
    fn test_adversarial_hostile_caller_long_kind_and_null_bytes() {
        let hostile_kind = std::iter::repeat('a').take(10_000).collect::<String>() + "\0";
        let fields = allowed_fields(&hostile_kind);
        assert!(fields.is_empty());

        let mut e = Map::new();
        e.insert("kind".to_string(), Value::String("".to_string()));
        let _ = validate_new(&hostile_kind, &e); // Should not panic
    }
}
