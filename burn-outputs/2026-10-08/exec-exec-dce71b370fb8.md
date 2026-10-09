# Burn execution exec-dce71b370fb8

- ts: 2026-10-08T20:27:47Z
- lane: nvidia
- task_id: task-0a20282782cb
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for allowed_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3525c8e8581ebd6f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15521
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-dce71b370fb8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-dce71b370fb8.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_allowed_fields {
    use super::{allowed_fields, kind_value, validate_new, required_fields, StoreError};
    use serde_json::{Map, Value};

    #[test]
    fn test_allowed_fields_happy_path() {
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
        assert_eq!(allowed_fields("supersessions"), &["kind", "from", "to", "reason"]);
        assert_eq!(allowed_fields("unknown_kind"), &[] as &[&str]);
    }

    #[test]
    fn test_kind_value_happy_path() {
        assert_eq!(kind_value("constitution"), "principle");
        assert_eq!(kind_value("contracts"), "contract");
        assert_eq!(kind_value("decisions"), "decision");
        assert_eq!(kind_value("supersessions"), "supersession");
        assert_eq!(kind_value("unknown"), "");
    }

    #[test]
    fn test_validate_new_valid_record() {
        let mut e: Map<String, Value> = Map::new();
        e.insert("kind".to_string(), Value::String("principle".to_string()));
        e.insert("id".to_string(), Value::String("c1".to_string()));
        e.insert("statement".to_string(), Value::String("test".to_string()));
        e.insert("scope".to_string(), Value::String("global".to_string()));
        e.insert("authority".to_string(), Value::String("org".to_string()));
        e.insert("enforcement_point".to_string(), Value::String("ep".to_string()));
        e.insert("violation_behavior".to_string(), Value::String("warn".to_string()));
        e.insert("evidence_method".to_string(), Value::String("log".to_string()));
        e.insert("severity".to_string(), Value::String("low".to_string()));
        e.insert("status".to_string(), Value::String("active".to_string()));
        e.insert("rationale".to_string(), Value::String("reason".to_string()));
        e.insert("rfc_ref".to_string(), Value::String("rfc1".to_string()));
        e.insert("supersedes".to_string(), Value::String("".to_string())); // allowed empty
        assert!(validate_new("constitution", &e).is_ok());
    }

    #[test]
    fn test_validate_new_unknown_field_error() {
        let mut e: Map<String, Value> = Map::new();
        e.insert("kind".to_string(), Va
