# Burn execution exec-beeb6bc94c8e

- ts: 2026-10-08T20:33:13Z
- lane: nvidia
- task_id: task-ba79b42d8e1d
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for parse in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b290ab9f7200d3d3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16284
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-beeb6bc94c8e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-beeb6bc94c8e.txt

## Output excerpt

#[cfg(test)]
mod tests_parse {
    use super::*;
    use serde_json::json;

    #[test]
    fn test_command_happy() {
        let v = json!({
            "kind": "command",
            "exec": ["ls", "-l"]
        });
        let probe = parse(&v).expect("should parse");
        assert!(matches!(probe, ProbeDef::Command { exec } if exec == vec!["ls".to_string(), "-l".to_string()]));
    }

    #[test]
    fn test_http_happy_defaults() {
        let v = json!({
            "kind": "http",
            "url": "http://example.com"
        });
        let probe = parse(&v).expect("should parse");
        assert!(matches!(probe, ProbeDef::Http { method, url, expect_status, body_contains } if
            method == "GET" && url == "http://example.com" && expect_status == 200 && body_contains.is_none()));
    }

    #[test]
    fn test_file_boundary_no_expect() {
        let v = json!({
            "kind": "file",
            "path": "/some/path"
        });
        let probe = parse(&v).expect("should parse");
        assert!(matches!(probe, ProbeDef::File { path, expect_hash, min_size } if
            path == "/some/path" && expect_hash.is_none() && min_size.is_none()));
    }

    #[test]
    fn test_error_missing_kind() {
        let v = json!({});
        let err = parse(&v).expect_err("should error");
        assert_eq!(err, "probe missing kind");
    }

    #[test]
    fn test_error_command_empty_exec() {
        let v = json!({
            "kind": "command",
            "exec": []
        });
        let err = parse(&v).expect_err("should error");
        assert_eq!(err, "command probe needs non-empty exec");
    }

    #[test]
    fn test_adversarial_wrong_type_exec() {
        let v = json!({
            "kind": "command",
            "exec": "not an array"
        });
        let err = parse(&v).expect_err("should error");
        assert!(err.contains("command probe needs exec array"));
    }
}
