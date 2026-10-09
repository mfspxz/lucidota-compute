# Burn execution exec-342f1fc171bb

- ts: 2026-10-08T20:46:46Z
- lane: nvidia
- task_id: task-01a801b80b18
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for parse in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4ec20993e4367292
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 53566
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-342f1fc171bb"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-342f1fc171bb.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_parse {
    use super::*;
    use serde_json::json;

    #[test]
    fn test_parse_command_minimal() {
        let v = json!({ "kind": "command", "exec": ["ls"] });
        assert!(matches!(parse(&v), Ok(ProbeDef::Command { exec }) if exec == vec!["ls"]));
    }

    #[test]
    fn test_parse_http_defaults() {
        let v = json!({ "kind": "http", "url": "http://example.com" });
        match parse(&v).unwrap() {
            ProbeDef::Http { method, url, expect_status, body_contains } => {
                assert_eq!(method, "GET");
                assert_eq!(url, "http://example.com");
                assert_eq!(expect_status, 200);
                assert!(body_contains.is_none());
            }
            _ => panic!("expected Http"),
        }
    }

    #[test]
    fn test_parse_shell_with_script() {
        let v = json!({ "kind": "shell", "script": "echo hi" });
        match parse(&v).unwrap() {
            ProbeDef::Shell { script } => assert_eq!(script, "echo hi"),
            _ => panic!("expected Shell"),
        }
    }

    #[test]
    fn test_parse_missing_kind() {
        let v = json!({ "exec": ["ls"] });
        assert!(parse(&v).is_err());
    }

    #[test]
    fn test_parse_command_exec_non_string() {
        let v = json!({ "kind": "command", "exec": [42] });
        assert!(parse(&v).is_err());
    }

    #[test]
    fn test_parse_adversarial_extra_fields() {
        let v = json!({
            "kind": "http",
            "url": "http://example.com",
            "method": "POST",
            "expect": {
                "status": 201,
                "body_contains": "ok",
                "extra": {"deep": {"deeper": true}}
            },
            "extra_top": 123
        });
        match parse(&v).unwrap() {
            ProbeDef::Http { method, url, expect_status, body_contains } => {
                assert_eq!(method, "POST");
                assert_eq!(url, "http://example.com");
                assert_eq!(expect_status, 201);
                assert_eq!(body_contains, Some("ok".to_string()));
            }
            _ => panic!("expected Http"),
        }
    }
}

// Hardening pass (deterministic CI checks):
// - test_parse_command_minimal: CI runs `cargo test --quiet` and asserts this test passes.
// - test_parse_http_defaults: same.
// - test_parse_shell_with_script: same.
// - test_parse_missing_kind: same.
// - test_parse_command_exec_non_string: same.
// - test_parse_adversarial_extra_fields: same.
// Additionally, enable `cargo clippy -- -D warnings` to catch style/safety issues,
// and `cargo miri test` to detect undefined behavior in unsafe code (if any).
```
