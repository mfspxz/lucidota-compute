# Burn execution exec-de50f431695e

- ts: 2026-10-08T20:23:40Z
- lane: nvidia
- task_id: task-b856e0cef649
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for parse in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 22b1be4bd9412495
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24099
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-de50f431695e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-de50f431695e.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_parse {
    use super::*;
    use serde_json::{json, Value};

    #[test]
    fn test_command_happy_path() {
        let v = json!({
            "kind": "command",
            "exec": ["echo", "hello"]
        });
        let probe = parse(&v).expect("failed to parse command probe");
        assert!(matches!(probe, ProbeDef::Command { exec } if exec == vec!["echo".to_string(), "hello".to_string()]));
    }

    #[test]
    fn test_http_happy_path_boundary() {
        let v = json!({
            "kind": "http",
            "url": "http://example.com"
        });
        let probe = parse(&v).expect("failed to parse http probe");
        if let ProbeDef::Http { method, url, expect_status, body_contains } = probe {
            assert_eq!(method, "GET");
            assert_eq!(url, "http://example.com");
            assert_eq!(expect_status, 200);
            assert!(body_contains.is_none());
        } else {
            panic!("expected Http variant");
        }
    }

    #[test]
    fn test_file_happy_path_with_options() {
        let v = json!({
            "kind": "file",
            "path": "/tmp/test",
            "expect": {
                "sha256": "deadbeef",
                "min_size": 0
            }
        });
        let probe = parse(&v).expect("failed to parse file probe");
        if let ProbeDef::File { path, expect_hash, min_size } = probe {
            assert_eq!(path, "/tmp/test");
            assert_eq!(expect_hash, Some("deadbeef".to_string()));
            assert_eq!(min_size, Some(0));
        } else {
            panic!("expected File variant");
        }
    }

    #[test]
    fn test_error_missing_kind() {
        let v = json!({
            "exec": ["ls"]
        });
        let err = parse(&v).expect_err("should error on missing kind");
        assert_eq!(err, "probe missing kind");
    }

    #[test]
    fn test_error_command_empty_exec() {
        let v = json!({
            "kind": "command",
            "exec": []
        });
        let err = parse(&v).expect_err("should error on empty exec");
        assert_eq!(err, "command probe needs non-empty exec");
    }

    #[test]
    fn test_adversarial_malformed_exec_type() {
        let v = json!({
            "kind": "command",
            "exec": "not an array"
        });
        let err = parse(&v).expect_err("should error when exec is not an array");
        assert_eq!(err, "command probe needs exec array");
   
