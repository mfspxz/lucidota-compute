# Burn execution exec-d0e230d5cdc1

- ts: 2026-10-08T20:26:57Z
- lane: nvidia
- task_id: task-c5eb50e3a5a1
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for to_value in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 98071c33f68818f3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25469
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d0e230d5cdc1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d0e230d5cdc1.txt

## Output excerpt

#[cfg(test)]
mod tests_to_value {
    use super::*;
    use serde_json::{json, Value};

    #[test]
    fn test_command_happy_path() {
        let def = ProbeDef::Command { exec: "echo hello".to_string() };
        let val = to_value(&def);
        assert_eq!(val, json!({"kind":"command","exec":"echo hello"}));
    }

    #[test]
    fn test_http_happy_path_with_body() {
        let def = ProbeDef::Http {
            method: "POST".to_string(),
            url: "https://api.example.com".to_string(),
            expect_status: 201,
            body_contains: Some("Created".to_string()),
        };
        let val = to_value(&def);
        let expected = json!({
            "kind": "http",
            "method": "POST",
            "url": "https://api.example.com",
            "expect": {
                "status": 201,
                "body_contains": "Created"
            }
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_file_boundary_both_present() {
        let def = ProbeDef::File {
            path: "/data.bin".to_string(),
            expect_hash: Some("deadbeef".repeat(8)), // 64 hex chars
            min_size: Some(1024),
        };
        let val = to_value(&def);
        let expected = json!({
            "kind": "file",
            "path": "/data.bin",
            "expect": {
                "sha256": "deadbeefdeadbeefdeadbeefdeadbeefdeadbeefdeadbeefdeadbeefdeadbeef",
                "min_size": 1024
            }
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_http_error_path_missing_body_contains() {
        let def = ProbeDef::Http {
            method: "GET".to_string(),
            url: "http://example.com".to_string(),
            expect_status: 404,
            body_contains: None,
        };
        let val = to_value(&def);
        let expected = json!({
            "kind": "http",
            "method": "GET",
            "url": "http://example.com",
            "expect": {
                "status": 404
            }
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_file_error_path_no_hash_no_min() {
        let def = ProbeDef::File {
            path: "/empty".to_string(),
            expect_hash: None,
            min_size: None,
        };
        let val = to_value(&def);
        let expected = json!({
            "kind": "file",
            "path": "/empty",
            "expect": {}
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_adversarial_contract_duplicate_keys() {
        let mut expect = Vec::new();
        expect.push(("alpha".to_string(), json!(1)));
        expect.push(("alpha".to_string(), json!(99))); // duplicate, should overwrite
        let def = ProbeDef::Contract {
            path: "dupe.wasm".to_string(),
            expect,
        };
        let val = to_value(&def);
        let expected = json!({
            "kind": "contract",
            "path": "dupe.wasm",
            "expect": {
   
