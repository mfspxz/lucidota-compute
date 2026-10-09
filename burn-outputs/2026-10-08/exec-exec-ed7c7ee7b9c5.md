# Burn execution exec-ed7c7ee7b9c5

- ts: 2026-10-08T21:09:00Z
- lane: nvidia
- task_id: task-4e46f86f1bdf
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for parse in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8ab5909b461fe3e5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14246
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ed7c7ee7b9c5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ed7c7ee7b9c5.txt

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
        let probe = parse(&v).expect("should parse command probe");
        assert!(matches!(probe, ProbeDef::Command { exec } if exec == vec!["ls".to_string(), "-l".to_string()]));
    }

    #[test]
    fn test_parse_http_happy_defaults() {
        let v = json!({
            "kind": "http",
            "url": "http://example.com"
        });
        let probe = parse(&v).expect("should parse http probe");
        assert!(matches!(probe, ProbeDef::Http { method, url, expect_status, body_contains } if
            method == "GET" &&
            url == "http://example.com" &&
            expect_status == 200 &&
            body_contains.is_none()
        ));
    }

    #[test]
    fn test_parse_shell_happy() {
        let v = json!({
            "kind": "shell",
            "script": "echo hello"
        });
        let probe = parse(&v).expect("should parse shell probe");
        assert!(matches!(probe, ProbeDef::Shell { script } if script == "echo hello"));
    }

    #[test]
    fn test_parse_file_boundary() {
        let v = json!({
            "kind": "file",
            "path": "/tmp/test"
        });
        let probe = parse(&v).expect("should parse file probe with missing opts");
        assert!(matches!(probe, ProbeDef::File { path, expect_hash, min_size } if
            path == "/tmp/test" &&
            expect_hash.is_none() &&
            min_size.is_none()
        ));
    }

    #[test]
    fn test_parse_command_error_missing_exec() {
        let v = json!({
            "kind": "command"
        });
        let err = parse(&v).expect_err("should error on missing exec");
        assert_eq!(err, "command probe needs exec array");
    }

    #[test]
    fn test_parse_http_error_missing_url() {
        let v = json!({
            "kind": "http",
            "method": "POST"
        });
        let err = parse(&v).expect_err("should error on missing url");
        assert_eq!(err, "http probe needs url");
    }

    #[test]
    fn test_parse_adversarial_non_object() {
        let v = json!("just a string");
        let err = parse(&v).expect_err("should reject non-object");
        assert_eq!(err, "probe must be an object");
    }
}
