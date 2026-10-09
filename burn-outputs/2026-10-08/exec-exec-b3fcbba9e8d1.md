# Burn execution exec-b3fcbba9e8d1

- ts: 2026-10-08T20:36:29Z
- lane: nvidia
- task_id: task-29cf7eebea13
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for to_value in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a5b7f10b8be6d85e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16549
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b3fcbba9e8d1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b3fcbba9e8d1.txt

## Output excerpt

#[cfg(test)]
mod tests_to_value {
    use super::*;
    use serde_json::json;
    use serde_json::Value;

    #[test]
    fn test_command_happy_path() {
        let def = ProbeDef::Command { exec: "ls -la".to_string() };
        let val = to_value(&def);
        let expected = json!({ "kind": "command", "exec": "ls -la" });
        assert_eq!(val, expected);
        // Deterministic check: exact match with expected json! macro.
    }

    #[test]
    fn test_http_happy_path_with_body() {
        let def = ProbeDef::Http {
            method: "POST".to_string(),
            url: "https://api.example.com".to_string(),
            expect_status: 201,
            body_contains: Some("created".to_string()),
        };
        let val = to_value(&def);
        let expected = json!({
            "kind": "http",
            "method": "POST",
            "url": "https://api.example.com",
            "expect": {
                "status": 201,
                "body_contains": "created"
            }
        });
        assert_eq!(val, expected);
        // Deterministic check: compare nested object fields.
    }

    #[test]
    fn test_file_boundary_min_size_zero() {
        let def = ProbeDef::File {
            path: "/tmp/zero".to_string(),
            expect_hash: None,
            min_size: Some(0),
        };
        let val = to_value(&def);
        let expected = json!({
            "kind": "file",
            "path": "/tmp/zero",
            "expect": {
                "min_size": 0
            }
        });
        assert_eq!(val, expected);
        // Deterministic check: ensure zero-valued field is present.
    }

    #[test]
    fn test_unixsocket_error_path_no_optional() {
        let def = ProbeDef::UnixSocket {
            path: "/var/run/mysock".to_string(),
            send: None,
            expect_contains: None,
        };
        let val = to_value(&def);
        let expected = json!({
            "kind": "unixsocket",
            "path": "/var/run/mysock"
        });
        assert_eq!(val, expected);
        // Deterministic check: optional fields omitted when None.
    }

    #[test]
    fn test_contract_error_path_empty_expect() {
        let def = ProbeDef::Contract {
            path: "contract.wasm".to_string(),
            expect: vec![],
        };
        let val = to_value(&def);
        let expected = json!({
            "kind": "contract",
            "path": "contract.wasm",
            "expect": {}
        });
        assert_eq!(val, expected);
        // Deterministic check: empty map serialized as empty object.
    }

    #[test]
    fn test_adversarial_shell_script_with_quotes_and_newlines() {
        let script = r#"echo "Hello,\nworld!""#.to_string();
        let def = ProbeDef::Shell { script };
        let val = to_value(&def);
        let expected = json!({ "kind": "shell", "script": r#"echo "Hello,\nworld!""# });
        assert_eq!(val, expected);
        // Deterministic check: JSON properly escapes embedded q
