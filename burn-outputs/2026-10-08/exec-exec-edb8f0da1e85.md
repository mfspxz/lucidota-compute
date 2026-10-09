# Burn execution exec-edb8f0da1e85

- ts: 2026-10-08T21:09:24Z
- lane: nvidia
- task_id: task-500fc6b28155
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for to_value in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1303354ea52b5d3a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 36484
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-edb8f0da1e85"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-edb8f0da1e85.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_to_value {
    use super::*;
    use serde_json::json;

    #[test]
    fn test_command_happy_path() {
        let def = ProbeDef::Command { exec: "ls -l".into() };
        let val = to_value(&def);
        assert_eq!(val, json!({"kind":"command","exec":"ls -l"}));
    }

    #[test]
    fn test_http_with_optional_body() {
        let def = ProbeDef::Http {
            method: "GET".into(),
            url: "http://example.com".into(),
            expect_status: 200,
            body_contains: Some("OK".into()),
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
    fn test_file_boundary() {
        let def = ProbeDef::File {
            path: "/tmp/file".into(),
            expect_hash: Some("abc123".into()),
            min_size: Some(0),
        };
        let val = to_value(&def);
        let expected = json!({
            "kind":"file",
            "path":"/tmp/file",
            "expect":{
                "sha256":"abc123",
                "min_size":0
            }
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_unixsocket_missing_optional() {
        let def = ProbeDef::UnixSocket {
            path: "/var/run/sock".into(),
            send: None,
            expect_contains: None,
        };
        let val = to_value(&def);
        let expected = json!({
            "kind":"unixsocket",
            "path":"/var/run/sock"
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_contract_empty_expect() {
        let def = ProbeDef::Contract {
            path: "/contract.wasm".into(),
            expect: vec![],
        };
        let val = to_value(&def);
        let expected = json!({
            "kind":"contract",
            "path":"/contract.wasm",
            "expect":{}
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_adversarial_large_strings() {
        let huge = "A".repeat(10_000);
        let def = ProbeDef::Shell { script: huge.clone() };
        let val = to_value(&def);
        assert_eq!(val, json!({"kind":"shell","script":huge}));
    }
}
```
