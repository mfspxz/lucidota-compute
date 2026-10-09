# Burn execution exec-db1aa60c3203

- ts: 2026-10-08T20:56:12Z
- lane: nvidia
- task_id: task-00fcb2a28f29
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for to_value in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7679058113224c4d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 33225
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-db1aa60c3203"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-db1aa60c3203.txt

## Output excerpt

Internal reasoning: plan six tests covering happy paths, missing optionals, and adversarial input.

```rust
#[cfg(test)]
mod tests_to_value {
    use super::{ProbeDef, to_value};
    use serde_json::{json, Value};

    #[test]
    fn test_command_happy_path() {
        let def = ProbeDef::Command {
            exec: vec!["echo".into(), "hello".into()],
        };
        let expected = json!({
            "kind": "command",
            "exec": vec!["echo", "hello"]
        });
        assert_eq!(to_value(&def), expected);
    }

    #[test]
    fn test_http_with_body_contains() {
        let def = ProbeDef::Http {
            method: "POST".into(),
            url: "https://example.com".into(),
            expect_status: 201,
            body_contains: Some("OK".into()),
        };
        let expected = json!({
            "kind": "http",
            "method": "POST",
            "url": "https://example.com",
            "expect": {
                "status": 201,
                "body_contains": "OK"
            }
        });
        assert_eq!(to_value(&def), expected);
    }

    #[test]
    fn test_file_boundary_values() {
        let def = ProbeDef::File {
            path: "/tmp/file".into(),
            expect_hash: Some("a".repeat(64)),
            min_size: Some(0),
        };
        let mut expect = serde_json::Map::new();
        expect.insert("sha256".into(), json!("a".repeat(64)));
        expect.insert("min_size".into(), json!(0));
        let expected = json!({
            "kind": "file",
            "path": "/tmp/file",
            "expect": expect
        });
        assert_eq!(to_value(&def), expected);
    }

    #[test]
    fn test_http_missing_optional_body() {
        let def = ProbeDef::Http {
            method: "GET".into(),
            url: "http://localhost".into(),
            expect_status: 404,
            body_contains: None,
        };
        let expected = json!({
            "kind": "http",
            "method": "GET",
            "url": "http://localhost",
            "expect": {
                "status": 404
            }
        });
        assert_eq!(to_value(&def), expected);
    }

    #[test]
    fn test_unix_socket_missing_optional_fields() {
        let def = ProbeDef::UnixSocket {
            path: "/var/run/sock".into(),
            send: None,
            expect_contains: None,
        };
        let mut map = serde_json::Map::new();
        map.insert("kind".into(), json!("unixsocket"));
        map.insert("path".into(), json!("/var/run/sock"));
        let expected = Value::Object(map);
        assert_eq!(to_value(&def), expected);
    }

    #[test]
    fn test_adversarial_large_unicode_and_nested_contract() {
        let big = "🦀".repeat(10_000);
        let def = ProbeDef::Contract {
            path: big.clone(),
            expect: vec![
                ("nested".into(), json!({ "key": big })),
                ("empty".into(), json!("")),
            ],
        };
        let mut expect_map =
