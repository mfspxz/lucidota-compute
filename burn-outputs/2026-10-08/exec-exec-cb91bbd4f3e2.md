# Burn execution exec-cb91bbd4f3e2

- ts: 2026-10-08T20:12:36Z
- lane: nvidia
- task_id: task-cc917a2ac571
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for parse in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e6a8e91d8df6f9a6
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12444
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-cb91bbd4f3e2"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-cb91bbd4f3e2.txt

## Output excerpt

#[cfg(test)]
mod tests_parse {
    use super::*;
    use serde_json::json;

    #[test]
    fn test_parse_command_success() {
        let v = json!({
            "kind": "command",
            "exec": ["ls", "-l", "/tmp"]
        });
        let probe = parse(&v).expect("should parse command probe");
        match probe {
            ProbeDef::Command { exec } => {
                assert_eq!(exec, vec!["ls".to_string(), "-l".to_string(), "/tmp".to_string()]);
            }
            _ => panic!("expected Command variant"),
        }
    }

    #[test]
    fn test_parse_http_success_with_defaults() {
        let v = json!({
            "kind": "http",
            "url": "https://example.com/health"
        });
        let probe = parse(&v).expect("should parse http probe");
        match probe {
            ProbeDef::Http { method, url, expect_status, body_contains } => {
                assert_eq!(method, "GET");
                assert_eq!(url, "https://example.com/health");
                assert_eq!(expect_status, 200);
                assert!(body_contains.is_none());
            }
            _ => panic!("expected Http variant"),
        }
    }

    #[test]
    fn test_parse_file_success_with_hash_and_min_size() {
        let v = json!({
            "kind": "file",
            "path": "/etc/passwd",
            "expect": {
                "sha256": "abcd1234",
                "min_size": 1024
            }
        });
        let probe = parse(&v).expect("should parse file probe");
        match probe {
            ProbeDef::File { path, expect_hash, min_size } => {
                assert_eq!(path, "/etc/passwd");
                assert_eq!(expect_hash, Some("abcd1234".to_string()));
                assert_eq!(min_size, Some(1024));
            }
            _ => panic!("expected File variant"),
        }
    }

    #[test]
    fn test_parse_missing_kind() {
        let v = json!({
            "exec": ["echo", "hi"]
        });
        let err = parse(&v).expect_err("should error on missing kind");
        assert_eq!(err, "probe missing kind");
    }

    #[test]
    fn test_parse_command_empty_exec() {
        let v = json!({
            "kind": "command",
            "exec": []
        });
        let err = parse(&v).expect_err("should error on empty exec");
        assert_eq!(err, "command probe needs non-empty exec");
    }

    #[test]
    fn test_parse_adversarial_wrong_types() {
        // exec is a string instead of array, expect.status is a string, etc.
        let v = json!({
            "kind": "command",
            "exec": "not-an-array"
        });
        let err = parse(&v).expect_err("should error when exec is not an array");
        assert!(err.contains("command probe needs exec array"));

        let v2 = json!({
            "kind": "http",
            "url": "http://example.com",
            "expect": {
                "status": "not-a-number"
            }
        });
        let err2 = parse(&v2).expect_err("should er
