# Burn execution exec-61e75ff2dcdc

- ts: 2026-10-08T20:36:21Z
- lane: nvidia
- task_id: task-5ebeed60d58c
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for parse in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a130bf8a160bdae0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 10133
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-61e75ff2dcdc"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-61e75ff2dcdc.txt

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
        assert!(matches!(
            parse(&v).unwrap(),
            ProbeDef::Command { exec } if exec == vec!["ls".to_string(), "-l".to_string()]
        ));
    }

    #[test]
    fn test_parse_http_happy() {
        let v = json!({
            "kind": "http",
            "url": "http://example.com",
            "method": "POST",
            "expect": { "status": 201, "body_contains": "OK" }
        });
        let p = parse(&v).unwrap();
        if let ProbeDef::Http { method, url, expect_status, body_contains } = p {
            assert_eq!(method, "POST");
            assert_eq!(url, "http://example.com");
            assert_eq!(expect_status, 201);
            assert_eq!(body_contains, Some("OK".to_string()));
        } else {
            panic!("wrong variant");
        }
    }

    #[test]
    fn test_parse_file_happy() {
        let v = json!({
            "kind": "file",
            "path": "/tmp/test",
            "expect": { "sha256": "abcd1234", "min_size": 10 }
        });
        let p = parse(&v).unwrap();
        if let ProbeDef::File { path, expect_hash, min_size } = p {
            assert_eq!(path, "/tmp/test");
            assert_eq!(expect_hash, Some("abcd1234".to_string()));
            assert_eq!(min_size, Some(10));
        } else {
            panic!("wrong variant");
        }
    }

    #[test]
    fn test_parse_command_missing_exec() {
        let v = json!({ "kind": "command" });
        assert!(parse(&v).is_err());
    }

    #[test]
    fn test_parse_http_missing_url() {
        let v = json!({ "kind": "http", "method": "GET" });
        assert!(parse(&v).is_err());
    }

    #[test]
    fn test_parse_adversarial_kind_wrong_type() {
        // kind is a number instead of string; should error
        let v = json!({ "kind": 42, "exec": ["ls"] });
        assert!(parse(&v).is_err());
    }
}
