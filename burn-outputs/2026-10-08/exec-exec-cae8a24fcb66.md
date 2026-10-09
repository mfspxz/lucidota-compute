# Burn execution exec-cae8a24fcb66

- ts: 2026-10-08T20:57:01Z
- lane: nvidia
- task_id: task-5d4fe7c3a76d
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for allowed_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 42b97fa42d94a182
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21321
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-cae8a24fcb66"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-cae8a24fcb66.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_allowed_fields {
    use crate::store::{allowed_fields, kind_value, validate_new, StoreError, Map, Value};

    #[test]
    fn test_allowed_fields_known_kinds() {
        assert_eq!(
            allowed_fields("constitution"),
            &[
                "kind", "id", "statement", "scope", "authority", "enforcement_point",
                "violation_behavior", "evidence_method", "severity", "status",
                "rationale", "rfc_ref", "supersedes",
            ]
        );
        assert_eq!(
            allowed_fields("contracts"),
            &[
                "kind", "id", "subject", "text", "inputs", "outputs", "errors",
                "authorization", "side_effects", "determinism", "version",
                "evidence_requirements", "constitution", "decisions", "status",
            ]
        );
        assert_eq!(
            allowed_fields("decisions"),
            &[
                "kind", "id", "question", "title", "decision", "alternatives",
                "reason", "evidence", "author", "status", "supersedes",
            ]
        );
        assert_eq!(
            allowed_fields("supersessions"),
            &["kind", "from", "to", "reason"]
        );
    }

    #[test]
    fn test_allowed_fields_unknown_kind_returns_empty() {
        assert!(allowed_fields("unknown").is_empty());
        assert!(allowed_fields("").is_empty());
    }

    #[test]
    fn test_allowed_fields_slice_elements_are_str() {
        for kind in &["constitution", "contracts", "decisions", "supersessions"] {
            for &field in allowed_fields(kind) {
                let _: &'static str = field;
            }
        }
    }

    #[test]
    fn test_validate_new_rejects_unknown_field() {
        let mut e = Map::new();
        e.insert("kind".to_string(), Value::String("principle".to_string()));
        e.insert("id".to_string(), Value::String("1".to_string()));
        e.insert("bogus".to_string(), Value::String("x".to_string()));
        let err = validate_new("constitution", &e).unwrap_err();
        assert!(matches!(err, StoreError::Semantic(_)));
        assert_eq!(
            err.to_string(),
            "constitution: unknown field \"bogus\" — not in schema-2 allowlist"
        );
    }

    #[test]
    fn test_validate_new_rejects_missing_required_field() {
        let mut e = Map::new();
        e.insert("kind".to_string(), Value::String("principle".to_string()));
        e.insert("id".to_string(), Value::String("1".to_string()));
        // omit required "statement"
        let err = validate_new("constitution", &e).unwrap_err();
        assert!(matches!(err, StoreError::Semantic(_)));
        assert!(err.to_string().contains("required field \"statement\""));
    }

    #[test]
    fn test_validate_new_adversarial_hostile_input() {
        let mut e = Map::new();
        e.insert("kind".to_string(), Value::String("principle".to_string()));
        e.insert("id".to_string(), Value::String("".to_string()
