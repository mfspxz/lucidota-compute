# Burn execution exec-c74941afef02

- ts: 2026-10-08T20:39:37Z
- lane: nvidia
- task_id: task-9818cb94762f
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for parse in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d8263c499f640153
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12151
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c74941afef02"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c74941afef02.txt

## Output excerpt

#[cfg(test)]
mod tests_parse {
    use super::*;
    use serde_json::json;

    #[test]
    fn test_parse_command_happy() {
        let v = json!({
            "kind": "command",
            "exec": ["ls", "-l"]
        });
        assert!(matches!(parse(&v), Ok(ProbeDef::Command { exec }) if exec == vec!["ls".to_string(), "-l".to_string()]));
    }

    #[test]
    fn test_parse_http_happy_with_defaults() {
        let v = json!({
            "kind": "http",
            "url": "http://example.com"
        });
        assert!(matches!(parse(&v), Ok(ProbeDef::Http { method, url, expect_status, body_contains }) if
            method == "GET" &&
            url == "http://example.com" &&
            expect_status == 200 &&
            body_contains.is_none()
        ));
    }

    #[test]
    fn test_parse_file_boundary() {
        let v = json!({
            "kind": "file",
            "path": "/etc/passwd",
            "expect": {
                "sha256": "abc123",
                "min_size": 0
            }
        });
        assert!(matches!(parse(&v), Ok(ProbeDef::File { path, expect_hash, min_size }) if
            path == "/etc/passwd" &&
            expect_hash == Some("abc123".to_string()) &&
            min_size == Some(0)
        ));
    }

    #[test]
    fn test_parse_error_missing_kind() {
        let v = json!({
            "exec": ["ls"]
        });
        assert!(parse(&v).is_err());
    }

    #[test]
    fn test_parse_error_command_exec_not_array() {
        let v = json!({
            "kind": "command",
            "exec": "not-an-array"
        });
        assert!(parse(&v).is_err());
    }

    #[test]
    fn test_parse_adversarial_kind_is_number() {
        let v = json!({
            "kind": 123,
            "exec": ["ls"]
        });
        assert!(parse(&v).is_err());
    }
}
