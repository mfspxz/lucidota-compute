# Burn execution exec-e651de0f6dbd

- ts: 2026-10-08T20:20:20Z
- lane: nvidia
- task_id: task-10d9bfbe873e
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for to_value in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 949eba414def2f9e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15124
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e651de0f6dbd"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e651de0f6dbd.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_to_value {
    use super::*;
    use serde_json::{json, Value};

    #[test]
    fn test_command_happy_path() {
        let def = ProbeDef::Command {
            exec: "ls -la".to_string(),
        };
        let val = to_value(&def);
        assert_eq!(
            val,
            json!({
                "kind": "command",
                "exec": "ls -la"
            })
        );
    }

    #[test]
    fn test_http_happy_path_with_body() {
        let def = ProbeDef::Http {
            method: "POST".to_string(),
            url: "https://api.example.com/resource".to_string(),
            expect_status: 201,
            body_contains: Some("created".to_string()),
        };
        let val = to_value(&def);
        assert_eq!(
            val,
            json!({
                "kind": "http",
                "method": "POST",
                "url": "https://api.example.com/resource",
                "expect": {
                    "status": 201,
                    "body_contains": "created"
                }
            })
        );
    }

    #[test]
    fn test_file_boundary_options() {
        // No hash, min_size = 0 (boundary)
        let def = ProbeDef::File {
            path: "/tmp/empty".to_string(),
            expect_hash: None,
            min_size: Some(0),
        };
        let val = to_value(&def);
        assert_eq!(
            val,
            json!({
                "kind": "file",
                "path": "/tmp/empty",
                "expect": {
                    "min_size": 0
                }
            })
        );

        // Hash present, no min_size
        let def2 = ProbeDef::File {
            path: "/tmp/file".to_string(),
            expect_hash: Some("abcd1234".to_string()),
            min_size: None,
        };
        let val2 = to_value(&def2);
        assert_eq!(
            val2,
            json!({
                "kind": "file",
                "path": "/tmp/file",
                "expect": {
                    "sha256": "abcd1234"
                }
            })
        );
    }

    #[test]
    fn test_unixsocket_error_path_none_fields() {
        let def = ProbeDef::UnixSocket {
            path: "/var/run/mysock".to_string(),
            send: None,
            expect_contains: None,
        };
        let val = to_value(&def);
        assert_eq!(
            val,
            json!({
                "kind": "unixsocket",
                "path": "/var/run/mysock",
            })
        );
    }

    #[test]
    fn test_contract_error_path_empty_expect() {
        let def = ProbeDef::Contract {
            path: "/contracts/demo.wasm".to_string(),
            expect: Vec::new(),
        };
        let val = to_value(&def);
        assert_eq!(
            val,
            json!({
                "kind": "contract",
                "path": "/contracts/demo.wasm",
                "expect": {}
            })
        );
    }

    #[test]
    #[should_panic]
    fn
