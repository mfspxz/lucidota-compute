# Burn execution exec-87bbc035e3d5

- ts: 2026-10-08T20:15:57Z
- lane: nvidia
- task_id: task-39c266c30e67
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for to_value in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 672b2e22c897b6c6
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18822
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-87bbc035e3d5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-87bbc035e3d5.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_to_value {
    use super::*;
    use serde_json::{json, Value};

    #[test]
    fn test_to_value_command_happy() {
        let d = ProbeDef::Command {
            exec: "echo hello".into(),
        };
        let v = to_value(&d);
        assert_eq!(v["kind"], json!("command"));
        assert_eq!(v["exec"], json!("echo hello"));
        // No extra fields
        assert_eq!(v.as_object().unwrap().len(), 2);
    }

    #[test]
    fn test_to_value_http_happy() {
        let d = ProbeDef::Http {
            method: "GET".into(),
            url: "https://example.com".into(),
            expect_status: 200,
            body_contains: Some("OK".into()),
        };
        let v = to_value(&d);
        assert_eq!(v["kind"], json!("http"));
        assert_eq!(v["method"], json!("GET"));
        assert_eq!(v["url"], json!("https://example.com"));
        let expect = &v["expect"];
        assert_eq!(expect["status"], json!(200));
        assert_eq!(expect["body_contains"], json!("OK"));
        assert_eq!(expect.as_object().unwrap().len(), 2);
    }

    #[test]
    fn test_to_value_file_happy() {
        let d = ProbeDef::File {
            path: "/tmp/file".into(),
            expect_hash: Some("abcd1234".into()),
            min_size: Some(1024),
        };
        let v = to_value(&d);
        assert_eq!(v["kind"], json!("file"));
        assert_eq!(v["path"], json!("/tmp/file"));
        let expect = &v["expect"];
        assert_eq!(expect["sha256"], json!("abcd1234"));
        assert_eq!(expect["min_size"], json!(1024));
        assert_eq!(expect.as_object().unwrap().len(), 2);
    }

    #[test]
    fn test_to_value_http_error_path_no_body_contains() {
        let d = ProbeDef::Http {
            method: "POST".into(),
            url: "http://localhost".into(),
            expect_status: 404,
            body_contains: None,
        };
        let v = to_value(&d);
        assert_eq!(v["kind"], json!("http"));
        assert_eq!(v["method"], json!("POST"));
        assert_eq!(v["url"], json!("http://localhost"));
        let expect = &v["expect"];
        assert_eq!(expect["status"], json!(404));
        // body_contains should be absent
        assert!(!expect.as_object().unwrap().contains_key("body_contains"));
        assert_eq!(expect.as_object().unwrap().len(), 1);
    }

    #[test]
    fn test_to_value_file_error_path_no_expect() {
        let d = ProbeDef::File {
            path: "/dev/null".into(),
            expect_hash: None,
            min_size: None,
        };
        let v = to_value(&d);
        assert_eq!(v["kind"], json!("file"));
        assert_eq!(v["path"], json!("/dev/null"));
        let expect = &v["expect"];
        // expect object should be empty
        assert!(expect.as_object().unwrap().is_empty());
    }

    #[test]
    fn test_to_value_contract_adversarial_duplicate_keys() {
        // Adversarial: supply duplicate keys in expect list; later should win.
        let mut expect_v
