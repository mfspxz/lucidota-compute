# Burn execution exec-3c450c454c76

- ts: 2026-10-08T20:43:03Z
- lane: nvidia
- task_id: task-fafbb475f1fa
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for to_value in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 80e07babbfd2261c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23119
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3c450c454c76"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3c450c454c76.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_to_value {
    use super::*;
    use serde_json::{json, Value};

    #[test]
    fn test_command_happy() {
        let def = ProbeDef::Command { exec: "ls -la".to_string() };
        let val = to_value(&def);
        let expected = json!({"kind":"command","exec":"ls -la"});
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
        let expected = json!({
            "kind":"http",
            "method":"GET",
            "url":"http://example.com",
            "expect":{
                "status":200,
                "body_contains":"OK"
            }
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_http_boundary_no_body() {
        let def = ProbeDef::Http {
            method: "POST".to_string(),
            url: "".to_string(),
            expect_status: 0,
            body_contains: None,
        };
        let val = to_value(&def);
        let expected = json!({
            "kind":"http",
            "method":"POST",
            "url":"",
            "expect":{
                "status":0
            }
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_file_happy_with_hash_and_size() {
        let def = ProbeDef::File {
            path: "/tmp/file".to_string(),
            expect_hash: Some("abcd1234".to_string()),
            min_size: Some(1024),
        };
        let val = to_value(&def);
        let expected = json!({
            "kind":"file",
            "path":"/tmp/file",
            "expect":{
                "sha256":"abcd1234",
                "min_size":1024
            }
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_file_boundary_none() {
        let def = ProbeDef::File {
            path: "/".to_string(),
            expect_hash: None,
            min_size: None,
        };
        let val = to_value(&def);
        let expected = json!({
            "kind":"file",
            "path":"/",
            "expect":{}
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_adversarial_unixsocket_large_inputs() {
        let huge = "A".repeat(10_000);
        let def = ProbeDef::UnixSocket {
            path: huge.clone(),
            send: Some(huge.clone()),
            expect_contains: Some(huge.clone()),
        };
        let val = to_value(&def);
        assert!(val.is_object());
        let obj = val.as_object().unwrap();
        assert_eq!(obj.get("kind").unwrap(), &Value::String("unixsocket".into()));
        assert_eq!(obj.get("path").unwrap(), &Value::String(huge.clone().into()));
        assert_eq!(obj.get("send").unwrap(), &Value::String(huge.clone().into()));
        let expect = obj.get("expect"
