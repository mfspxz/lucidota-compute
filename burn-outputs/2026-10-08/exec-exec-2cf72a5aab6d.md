# Burn execution exec-2cf72a5aab6d

- ts: 2026-10-08T20:52:45Z
- lane: nvidia
- task_id: task-96f429ea1f86
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for to_value in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 677c0adb2e3d9a89
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22013
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2cf72a5aab6d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2cf72a5aab6d.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_to_value {
    use super::*;
    use serde_json::{json, Value};

    #[test]
    fn test_command_happy() {
        let d = ProbeDef::Command {
            exec: "echo hello".to_string(),
        };
        let v = to_value(&d);
        assert_eq!(v["kind"], json!("command"));
        assert_eq!(v["exec"], json!("echo hello"));
    }

    #[test]
    fn test_http_happy_with_body() {
        let d = ProbeDef::Http {
            method: "POST".to_string(),
            url: "https://example.com/api".to_string(),
            expect_status: 201,
            body_contains: Some("success".to_string()),
        };
        let v = to_value(&d);
        assert_eq!(v["kind"], json!("http"));
        assert_eq!(v["method"], json!("POST"));
        assert_eq!(v["url"], json!("https://example.com/api"));
        assert_eq!(v["expect"]["status"], json!(201));
        assert_eq!(v["expect"]["body_contains"], json!("success"));
    }

    #[test]
    fn test_file_boundary() {
        // No optional fields
        let d_none = ProbeDef::File {
            path: "/tmp/file".to_string(),
            expect_hash: None,
            min_size: None,
        };
        let v_none = to_value(&d_none);
        assert_eq!(v_none["kind"], json!("file"));
        assert_eq!(v_none["path"], json!("/tmp/file"));
        assert!(v_none["expect"].is_object() && v_none["expect"].as_object().unwrap().is_empty());

        // With both optional fields set
        let d_some = ProbeDef::File {
            path: "/tmp/file".to_string(),
            expect_hash: Some("abcd1234".to_string()),
            min_size: Some(42),
        };
        let v_some = to_value(&d_some);
        assert_eq!(v_some["expect"]["sha256"], json!("abcd1234"));
        assert_eq!(v_some["expect"]["min_size"], json!(42));
    }

    #[test]
    fn test_error_path_negative_min_size() {
        // Though nonsensical, the function should still serialize negative numbers if given via u64 wrap.
        // We simulate by casting a negative i64 to u64 (wrap) to check serialization.
        let wrapped: u64 = (-1_i64) as u64;
        let d = ProbeDef::File {
            path: "ignored".to_string(),
            expect_hash: None,
            min_size: Some(wrapped),
        };
        let v = to_value(&d);
        // Expect the wrapped value to appear as a large unsigned number.
        assert_eq!(v["expect"]["min_size"], json!(wrapped));
    }

    #[test]
    fn test_error_path_contract_empty_expect() {
        let d = ProbeDef::Contract {
            path: "contract.wasm".to_string(),
            expect: Vec::new(),
        };
        let v = to_value(&d);
        assert_eq!(v["kind"], json!("contract"));
        assert_eq!(v["path"], json!("contract.wasm"));
        assert!(v["expect"].is_object() && v["expect"].as_object().unwrap().is_empty());
    }

    #[test]
    fn test_adversarial_hostile_strings() {
        // Strings containing JSON control characters, quotes, backslashes, Un
