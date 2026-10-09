# Burn execution exec-874b23fd84a1

- ts: 2026-10-08T20:59:10Z
- lane: nvidia
- task_id: task-2366accf35ee
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for to_value in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5356a0b9cbae5d60
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13211
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-874b23fd84a1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-874b23fd84a1.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_to_value {
    use super::{ProbeDef, to_value};
    use serde_json;
    use serde_json::Value;

    #[test]
    fn test_command_happy() {
        let def = ProbeDef::Command {
            exec: "ls -l /tmp".to_string(),
        };
        let val = to_value(&def);
        let expected = serde_json::json!({ "kind": "command", "exec": "ls -l /tmp" });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_http_happy_with_body() {
        let def = ProbeDef::Http {
            method: "POST".to_string(),
            url: "https://api.example.com/resource".to_string(),
            expect_status: 201,
            body_contains: Some("created".to_string()),
        };
        let val = to_value(&def);
        let expected = serde_json::json!({
            "kind": "http",
            "method": "POST",
            "url": "https://api.example.com/resource",
            "expect": {
                "status": 201,
                "body_contains": "created"
            }
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_file_boundary_min_size_zero() {
        let def = ProbeDef::File {
            path: "/var/log/app.log".to_string(),
            expect_hash: None,
            min_size: Some(0),
        };
        let val = to_value(&def);
        let expected = serde_json::json!({
            "kind": "file",
            "path": "/var/log/app.log",
            "expect": {
                "min_size": 0
            }
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_unixsocket_omits_optional_fields() {
        let def = ProbeDef::UnixSocket {
            path: "/var/run/mysock".to_string(),
            send: None,
            expect_contains: None,
        };
        let val = to_value(&def);
        let expected = serde_json::json!({
            "kind": "unixsocket",
            "path": "/var/run/mysock"
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_contract_empty_expect() {
        let def = ProbeDef::Contract {
            path: "contracts/example.wasm".to_string(),
            expect: Vec::new(),
        };
        let val = to_value(&def);
        let expected = serde_json::json!({
            "kind": "contract",
            "path": "contracts/example.wasm",
            "expect": {}
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_adversarial_http_long_unicode() {
        let long_method = "🚀".repeat(10_000); // huge unicode string
        let long_url = "https://example.com/".to_string() + &"x".repeat(50_000);
        let def = ProbeDef::Http {
            method: long_method.clone(),
            url: long_url.clone(),
            expect_status: 418,
            body_contains: Some("☕".repeat(1_000)),
        };
        let val = to_value(&def);
        // Ensure structure is correct; we only check that the fields are present and not panicked.
        assert_eq!(val["kind"], "http");
        assert_
