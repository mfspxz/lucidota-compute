# Burn execution exec-266291a8ff2c

- ts: 2026-10-08T20:46:13Z
- lane: nvidia
- task_id: task-2fb0d25ecedd
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for to_value in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 523a4d82b3cf9553
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18070
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-266291a8ff2c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-266291a8ff2c.txt

## Output excerpt

#[cfg(test)]
mod tests_to_value {
    use super::*;
    use serde_json::Value;

    #[test]
    fn test_command_happy() {
        let d = ProbeDef::Command { exec: "echo hello".to_string() };
        let v = to_value(&d);
        assert_eq!(v["kind"], Value::String("command".to_string()));
        assert_eq!(v["exec"], Value::String("echo hello".to_string()));
    }

    #[test]
    fn test_http_happy() {
        let d = ProbeDef::Http {
            method: "POST".to_string(),
            url: "https://api.test".to_string(),
            expect_status: 201,
            body_contains: Some("created".to_string()),
        };
        let v = to_value(&d);
        assert_eq!(v["kind"], Value::String("http".to_string()));
        assert_eq!(v["method"], Value::String("POST".to_string()));
        assert_eq!(v["url"], Value::String("https://api.test".to_string()));
        let expect = &v["expect"];
        assert_eq!(expect["status"], Value::Number(201.into()));
        assert_eq!(expect["body_contains"], Value::String("created".to_string()));
    }

    #[test]
    fn test_file_boundary() {
        let d = ProbeDef::File {
            path: "/etc/passwd".to_string(),
            expect_hash: Some("e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855".to_string()),
            min_size: Some(0),
        };
        let v = to_value(&d);
        assert_eq!(v["kind"], Value::String("file".to_string()));
        assert_eq!(v["path"], Value::String("/etc/passwd".to_string()));
        let expect = &v["expect"];
        assert_eq!(expect["sha256"], Value::String("e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855".to_string()));
        assert_eq!(expect["min_size"], Value::Number(0.into()));
    }

    #[test]
    fn test_unixsocket_missing_fields() {
        let d = ProbeDef::UnixSocket {
            path: "/tmp/sock".to_string(),
            send: None,
            expect_contains: None,
        };
        let v = to_value(&d);
        assert_eq!(v["kind"], Value::String("unixsocket".to_string()));
        assert_eq!(v["path"], Value::String("/tmp/sock".to_string()));
        assert!(!v.as_object().unwrap().contains_key("send"));
        assert!(!v.as_object().unwrap().contains_key("expect"));
    }

    #[test]
    fn test_contract_empty_expect() {
        let d = ProbeDef::Contract {
            path: "/contract.wasm".to_string(),
            expect: vec![],
        };
        let v = to_value(&d);
        assert_eq!(v["kind"], Value::String("contract".to_string()));
        assert_eq!(v["path"], Value::String("/contract.wasm".to_string()));
        let expect = &v["expect"];
        assert!(expect.is_object());
        let map = expect.as_object().unwrap();
        assert_eq!(map.len(), 0);
    }

    #[test]
    fn test_adversarial_long_strings() {
        let huge = "a".repeat(1_000_000);
        let d = ProbeDef::Command { exec: huge.clone() };
        let v = to_value(&d);
        assert_eq!(v["exec"], Value::String(huge))
