# Burn execution exec-c7c440d1ed28

- ts: 2026-10-08T21:03:32Z
- lane: nvidia
- task_id: task-61d5473e9633
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for read_strict in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b9c03c55a796a634
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19840
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c7c440d1ed28"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c7c440d1ed28.txt

## Output excerpt

#[cfg(test)]
mod tests_read_strict {
    use super::*;
    use serde_json::{Value, Map};
    use std::env;
    use std::fs;
    use std::io::Write;

    fn with_test_file<F, R>(kind: &str, content: &str, f: F) -> R
    where
        F: FnOnce() -> R,
    {
        let tmp_dir = env::temp_dir().join(format!("canon_test_{}", std::process::id()));
        fs::create_dir_all(&tmp_dir).ok();
        let _old_dir = env::set_current_dir(&tmp_dir).ok();
        let fname = format!("{}.jsonl", kind);
        let _ = fs::write(&fname, content);
        let result = f();
        let _ = env::set_current_dir(env::current_dir().unwrap_or_else(|_| env::temp_dir()));
        result
    }

    #[test]
    fn read_strict_empty_file_returns_empty() {
        let res = with_test_file("empty_kind", "", || read_strict("empty_kind"));
        assert_eq!(res, Ok(vec![]));
    }

    #[test]
    fn read_strict_single_valid_line() {
        let json = r#"{ "schema": 2, "id": "x" }"#;
        let res = with_test_file("single_kind", json, || read_strict("single_kind"));
        assert!(res.is_ok());
        let vec = res.expect("ok");
        assert_eq!(vec.len(), 1);
        assert_eq!(vec[0]["schema"], 2);
        assert_eq!(vec[0]["id"], "x");
    }

    #[test]
    fn read_strict_boundary_schema_values() {
        let line1 = r#"{ "schema": 1, "id": "a" }"#;
        let line2 = r#"{ "schema": 2, "id": "b" }"#;
        let content = format!("{}\n{}\n", line1, line2);
        let res = with_test_file("bound_kind", &content, || read_strict("bound_kind"));
        assert!(res.is_ok());
        let vec = res.expect("ok");
        assert_eq!(vec.len(), 2);
        assert_eq!(vec[0]["schema"], 1);
        assert_eq!(vec[1]["schema"], 2);
    }

    #[test]
    fn read_strict_missing_file_returns_empty() {
        // Ensure no file exists for this kind
        let res = read_strict("definitely_not_present");
        assert_eq!(res, Ok(vec![]));
    }

    #[test]
    fn read_strict_invalid_json_line_error() {
        let bad = "{ not valid json";
        let res = with_test_file("bad_kind", bad, || read_strict("bad_kind"));
        assert!(matches!(
            res,
            Err(StoreError::Corrupt { .. })
        ));
    }

    #[test]
    fn read_strict_adversarial_out_of_range_schema() {
        // Provide schema far below allowed minimum and far above maximum
        let low = r#"{ "schema": -9999, "id": "low" }"#;
        let high = r#"{ "schema": 9999, "id": "high" }"#;
        let content = format!("{}\n{}\n", low, high);
        let res = with_test_file("adv_kind", &content, || read_strict("adv_kind"));
        // Should fail on first line (low schema)
        assert!(matches!(
            res,
            Err(StoreError::Corrupt { ref msg, .. }) if msg.contains("unsupported schema")
        ));
    }
}
