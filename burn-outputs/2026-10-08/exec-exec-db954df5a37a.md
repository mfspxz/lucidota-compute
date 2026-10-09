# Burn execution exec-db954df5a37a

- ts: 2026-10-08T20:55:56Z
- lane: nvidia
- task_id: task-85c30ff6f7b7
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for parse in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ac9a681ff240bd92
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17318
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-db954df5a37a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-db954df5a37a.txt

## Output excerpt

#[cfg(test)]
mod tests_parse {
    use super::*;
    use serde_json::json;

    #[test]
    fn test_parse_command_happy() {
        let v = json!({
            "kind": "command",
            "exec": ["ls", "-l"]
        });
        let probe = parse(&v).expect("should parse");
        assert!(matches!(probe, ProbeDef::Command { exec } if exec == vec!["ls".to_string(), "-l".to_string()]));
    }

    #[test]
    fn test_parse_http_happy_defaults() {
        let v = json!({
            "kind": "http",
            "url": "http://example.com"
        });
        let probe = parse(&v).expect("should parse");
        if let ProbeDef::Http { method, url, expect_status, body_contains } = probe {
            assert_eq!(method, "GET");
            assert_eq!(url, "http://example.com");
            assert_eq!(expect_status, 200);
            assert_eq!(body_contains, None);
        } else {
            panic!("expected Http probe");
        }
    }

    #[test]
    fn test_parse_shell_happy() {
        let v = json!({
            "kind": "shell",
            "script": "echo hello"
        });
        let probe = parse(&v).expect("should parse");
        assert!(matches!(probe, ProbeDef::Shell { script } if script == "echo hello"));
    }

    #[test]
    fn test_parse_error_missing_kind() {
        let v = json!({});
        let err = parse(&v).expect_err("should fail");
        assert_eq!(err, "probe missing kind");
    }

    #[test]
    fn test_parse_error_command_empty_exec() {
        let v = json!({
            "kind": "command",
            "exec": []
        });
        let err = parse(&v).expect_err("should fail");
        assert_eq!(err, "command probe needs non-empty exec");
    }

    #[test]
    fn test_parse_adversarial_extra_nested() {
        let v = json!({
            "kind": "unknown",
            "foo": {"bar": [1,2,3]}
        });
        let err = parse(&v).expect_err("should fail");
        // Expect some error message; we just ensure it's an Err.
        assert!(!err.is_empty());
    }
}
