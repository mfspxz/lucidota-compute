# Burn execution exec-9ad87c9b95d9

- ts: 2026-10-08T20:27:48Z
- lane: nvidia
- task_id: task-f574ea7ed730
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for read_strict in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0cfedd4b65b77381
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20240
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9ad87c9b95d9"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9ad87c9b95d9.txt

## Output excerpt

#[cfg(test)]
mod tests_read_strict {
    use super::*;
    use std::fs;
    use std::io::Write;
    use serde_json::{json, Value, Map};

    /// Helper: create a file for `kind` containing the given lines.
    fn setup_file(kind: &str, lines: &[String]) {
        let path = file_for(kind).expect("file_for failed");
        if let Some(parent) = path.parent() {
            fs::create_dir_all(parent).expect("create parent dir");
        }
        let mut f = fs::File::create(&path).expect("create file");
        for line in lines {
            writeln!(f, "{}", line).expect("write line");
        }
    }

    #[test]
    fn reads_empty_file_returns_empty_vec() {
        setup_file("empty", &[]);
        let res = read_strict("empty").expect("read_strict should succeed");
        assert!(res.is_empty());
    }

    #[test]
    fn reads_single_valid_schema2_object() {
        let obj = json!({
            "schema": 2,
            "id": "test-id",
            "statement": "test statement",
            "scope": "test-scope",
            "authority": "test-auth",
            "enforcement_point": "test-ep",
            "violation_behavior": "test-vb",
            "evidence_method": "test-em",
            "severity": "high",
            "status": "active",
        });
        let line = obj.to_string();
        setup_file("constitution", &[line]);
        let res = read_strict("constitution").expect("read_strict should succeed");
        assert_eq!(res.len(), 1);
        let map = &res[0];
        assert_eq!(map.get("id").and_then(|v| v.as_str()), Some("test-id"));
        assert_eq!(map.get("schema").and_then(|v| v.as_i64()), Some(2));
    }

    #[test]
    fn reads_multiple_lines_skips_blank_and_comments() {
        let obj1 = json!({
            "schema": 2,
            "id": "a",
            "statement": "stmt a",
            "scope": "scope a",
            "authority": "auth a",
            "enforcement_point": "ep a",
            "violation_behavior": "vb a",
            "evidence_method": "em a",
            "severity": "low",
            "status": "ok",
        });
        let obj2 = json!({
            "schema": 2,
            "id": "b",
            "statement": "stmt b",
            "scope": "scope b",
            "authority": "auth b",
            "enforcement_point": "ep b",
            "violation_behavior": "vb b",
            "evidence_method": "em b",
            "severity": "medium",
            "status": "pending",
        });
        let lines = vec![
            "",
            "   ",
            obj1.to_string(),
            "# comment line",
            obj2.to_string(),
            "\n",
        ];
        setup_file("constitution", &lines);
        let res = read_strict("constitution").expect("read_strict should succeed");
        assert_eq!(res.len(), 2);
        assert_eq!(res[0]["id"].as_str(), Some("a"));
        assert_eq!(res[1]["id"].as_str(), Some("b"));
    }

    #[test]
    fn returns_error_on_io_failure() {
        // F
