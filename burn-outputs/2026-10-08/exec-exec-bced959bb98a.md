# Burn execution exec-bced959bb98a

- ts: 2026-10-08T20:20:11Z
- lane: nvidia
- task_id: task-ed259617cb98
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for parse in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: cc6fd3d53179dd9e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 8380
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-bced959bb98a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-bced959bb98a.txt

## Output excerpt

#[cfg(test)]
mod tests_parse {
    use super::*;
    use serde_json::json;

    #[test]
    fn parse_command_happy() {
        let v = json!({
            "kind": "command",
            "exec": ["ls", "-l"]
        });
        let probe = parse(&v).expect("should parse command probe");
        assert_eq!(probe, ProbeDef::Command { exec: vec!["ls".to_string(), "-l".to_string()] });
    }

    #[test]
    fn parse_http_happy_with_defaults() {
        let v = json!({
            "kind": "http",
            "url": "http://example.com"
        });
        let probe = parse(&v).expect("should parse http probe");
        assert_eq!(probe, ProbeDef::Http {
            method: "GET".to_string(),
            url: "http://example.com".to_string(),
            expect_status: 200,
            body_contains: None
        });
    }

    #[test]
    fn parse_file_boundary_min_size_zero() {
        let v = json!({
            "kind": "file",
            "path": "/tmp/test",
            "expect": { "min_size": 0 }
        });
        let probe = parse(&v).expect("should parse file probe");
        assert_eq!(probe, ProbeDef::File {
            path: "/tmp/test".to_string(),
            expect_hash: None,
            min_size: Some(0)
        });
    }

    #[test]
    fn parse_error_missing_kind() {
        let v = json!({ "exec": ["ls"] });
        let err = parse(&v).expect_err("should fail on missing kind");
        assert_eq!(err, "probe missing kind");
    }

    #[test]
    fn parse_error_command_empty_exec() {
        let v = json!({
            "kind": "command",
            "exec": []
        });
        let err = parse(&v).expect_err("should fail on empty exec");
        assert_eq!(err, "command probe needs non-empty exec");
    }

    #[test]
    fn parse_adversarial_extra_nested_fields() {
        let v = json!({
            "kind": "shell",
            "script": "echo hi",
            "_hidden": { "evil": true },
            "script": 42 // duplicate key, serde_json takes last
        });
        // The second "script" overwrites first with a number, causing parse to fail
        let err = parse(&v).expect_err("should fail when script is not a string");
        assert!(err.contains("shell probe needs script"));
    }
}
