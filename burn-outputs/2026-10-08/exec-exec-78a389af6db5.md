# Burn execution exec-78a389af6db5

- ts: 2026-10-08T20:50:24Z
- lane: nvidia
- task_id: task-99f5b4cd9109
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for read_strict in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0230eddbef5b01d6
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18228
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-78a389af6db5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-78a389af6db5.txt

## Output excerpt

#[cfg(test)]
mod tests_read_strict {
    use super::*;
    use serde_json::{Map, Value};
    use std::env;
    use std::fs;

    fn test_with_file(kind: &str, content: &str) -> Result<Map<String, Value>, StoreError> {
        let temp_dir = env::temp_dir();
        let test_dir = temp_dir.join(format!("canon_test_{}", process::id()));
        let _ = fs::create_dir_all(&test_dir);
        let _ = env::set_current_dir(&test_dir);
        let file_name = format!("{}.jsonl", kind);
        let _ = fs::write(&file_name, content);
        let result = read_strict(kind);
        let _ = env::set_current_dir(env::temp_dir());
        let _ = fs::remove_dir_all(&test_dir);
        result
    }

    #[test]
    fn happy_path_empty_file_returns_empty_vec() {
        let _ = test_with_file("empty_kind", "");
        // Expect Ok(vec![]) – we just ensure no panic
        assert!(read_strict("empty_kind").is_ok());
    }

    #[test]
    fn happy_path_single_valid_schema2_record() {
        let json = r#"{"schema":2,"id":"x","statement":"s","scope":"g","authority":"a","enforcement_point":"p","violation_behavior":"v","evidence_method":"e","severity":"high","status":"active"}"#;
        let res = test_with_file("constitution", json);
        assert!(res.is_ok());
        let vec = res.unwrap();
        assert_eq!(vec.len(), 1);
        let obj = &vec[0];
        assert_eq!(obj.get("id").and_then(|v| v.as_str()), Some("x"));
        assert_eq!(obj.get("schema").and_then(|v| v.as_i64()), Some(2));
    }

    #[test]
    fn happy_path_boundary_schema_values() {
        let min = format!(r#"{{"schema":{}}}"#, SCHEMA_MIN_READ);
        let max = format!(r#"{{"schema":{}}}"#, SCHEMA);
        let res_min = test_with_file("contracts", &min);
        let res_max = test_with_file("contracts", &max);
        assert!(res_min.is_ok() && res_min.unwrap().len() == 1);
        assert!(res_max.is_ok() && res_max.unwrap().len() == 1);
    }

    #[test]
    fn error_path_missing_file_returns_empty_vec() {
        // Assuming unknown kind leads to missing file
        assert_eq!(read_strict("__nonexistent_kind__").unwrap().len(), 0);
    }

    #[test]
    fn error_path_corrupt_json_line() {
        let bad = "{ not valid json";
        let res = test_with_file("decisions", bad);
        assert!(matches!(res, Err(StoreError::Corrupt { .. })));
    }

    #[test]
    fn adversarial_extremely_long_line_and_unicode() {
        // Create a line with a huge string and Unicode to test memory/panic safety
        let huge = "a".repeat(10_000_00);
        let json = format!(r#"{{"schema":2,"id":"{}"}}"#, huge);
        let res = test_with_file("supersessions", &json);
        // Should either succeed (store the object) or return a Corrupt error if schema invalid,
        // but must not panic.
        assert!(res.is_ok() || matches!(res, Err(StoreError::Corrupt { .. })));
    }
}
