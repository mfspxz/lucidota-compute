# Burn execution exec-eb3575ebb91d

- ts: 2026-10-08T20:44:04Z
- lane: nvidia
- task_id: task-14d400d2f142
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for allowed_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9898d64c2695ab61
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23195
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-eb3575ebb91d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-eb3575ebb91d.txt

## Output excerpt

#[cfg(test)]
mod tests_allowed_fields {
    use super::{allowed_fields, kind_value, validate_new};
    use serde_json::{Map, Value};
    use crate::StoreError;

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
        assert!(allowed_fields("constitution ").is_empty());
        assert!(allowed_fields(" constitution").is_empty());
    }

    #[test]
    fn test_allowed_fields_slice_elements_are_static() {
        let slice = allowed_fields("constitution");
        for &field in slice {
            assert!(
                field == "kind" || field == "id" || field == "statement" ||
                field == "scope" || field == "authority" || field == "enforcement_point" ||
                field == "violation_behavior" || field == "evidence_method" ||
                field == "severity" || field == "status" || field == "rationale" ||
                field == "rfc_ref" || field == "supersedes"
            );
        }
    }

    #[test]
    fn test_validate_new_rejects_unknown_field() {
        let mut e = Map::new();
        e.insert("kind".to_string(), Value::String("principle".to_string()));
        e.insert("id".to_string(), Value::String("1".to_string
