# Burn execution exec-5325aa6dc434

- ts: 2026-10-08T20:23:27Z
- lane: nvidia
- task_id: task-5f99b61e6ab1
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for to_value in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8a00351d3258c546
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 9133
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5325aa6dc434"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5325aa6dc434.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_to_value {
    use super::*;
    use serde_json::Value;

    #[test]
    fn test_command_happy() {
        let def = ProbeDef::Command {
            exec: "echo hello".to_string(),
        };
        let val = to_value(&def);
        let expected = serde_json::json!({
            "kind": "command",
            "exec": "echo hello"
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_http_happy_with_body() {
        let def = ProbeDef::Http {
            method: "GET".to_string(),
            url: "http://example.com".to_string(),
            expect_status: 200,
            body_contains: Some("OK".to_string()),
        };
        let val = to_value(&def);
        let expected = serde_json::json!({
            "kind": "http",
            "method": "GET",
            "url": "http://example.com",
            "expect": {
                "status": 200,
                "body_contains": "OK"
            }
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_file_boundary_min_size_zero() {
        let def = ProbeDef::File {
            path: "/tmp/file".to_string(),
            expect_hash: None,
            min_size: Some(0),
        };
        let val = to_value(&def);
        let expected = serde_json::json!({
            "kind": "file",
            "path": "/tmp/file",
            "expect": {
                "min_size": 0
            }
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_http_missing_body_contains() {
        let def = ProbeDef::Http {
            method: "POST".to_string(),
            url: "http://test".to_string(),
            expect_status: 404,
            body_contains: None,
        };
        let val = to_value(&def);
        let expected = serde_json::json!({
            "kind": "http",
            "method": "POST",
            "url": "http://test",
            "expect": {
                "status": 404
            }
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_unixsocket_no_send_no_expect() {
        let def = ProbeDef::UnixSocket {
            path: "/var/run/sock".to_string(),
            send: None,
            expect_contains: None,
        };
        let val = to_value(&def);
        let expected = serde_json::json!({
            "kind": "unixsocket",
            "path": "/var/run/sock"
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_adversarial_large_unicode_and_nuls() {
        // Hostile caller supplies huge strings, embedded nuls, and weird unicode.
        let huge = "🦀".repeat(10_000); // ~40KB
        let with_nul = format!("{}\0{}", huge, huge);
        let def = ProbeDef::Command {
            exec: with_nul.clone(),
        };
        // The function should not panic; it just clones the string into JSON.
        let val = to_value(&def);
        // Verify that the JSON value contains the exact string we passed.
        if let Value::Object(map)
