# Burn execution exec-3974fbdcbab7

- ts: 2026-10-08T20:49:25Z
- lane: nvidia
- task_id: task-f73845911cc2
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for parse in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d9ad0278385879bd
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18100
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3974fbdcbab7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3974fbdcbab7.txt

## Output excerpt

#[cfg(test)]
mod tests_parse {
    use super::*;
    use serde_json::json;

    #[test]
    fn test_command_happy() {
        let v = json!({
            "kind": "command",
            "exec": ["ls", "-l"]
        });
        assert_eq!(
            parse(&v).unwrap(),
            ProbeDef::Command {
                exec: vec!["ls".to_string(), "-l".to_string()]
            }
        );
    }

    #[test]
    fn test_http_happy() {
        let v = json!({
            "kind": "http",
            "url": "http://example.com",
            "method": "POST",
            "expect": {
                "status": 404,
                "body_contains": "Not Found"
            }
        });
        let def = parse(&v).unwrap();
        if let ProbeDef::Http {
            method,
            url,
            expect_status,
            body_contains,
        } = def
        {
            assert_eq!(method, "POST");
            assert_eq!(url, "http://example.com");
            assert_eq!(expect_status, 404);
            assert_eq!(body_contains, Some("Not Found".to_string()));
        } else {
            panic!("expected Http variant");
        }
    }

    #[test]
    fn test_file_happy() {
        let v = json!({
            "kind": "file",
            "path": "/tmp/file",
            "expect": {
                "sha256": "abc123",
                "min_size": 100
            }
        });
        let def = parse(&v).unwrap();
        if let ProbeDef::File {
            path,
            expect_hash,
            min_size,
        } = def
        {
            assert_eq!(path, "/tmp/file");
            assert_eq!(expect_hash, Some("abc123".to_string()));
            assert_eq!(min_size, Some(100));
        } else {
            panic!("expected File variant");
        }
    }

    #[test]
    fn test_error_missing_kind() {
        let v = json!({});
        let err = parse(&v).unwrap_err();
        assert!(err.contains("probe missing kind"));
    }

    #[test]
    fn test_error_command_missing_exec() {
        let v = json!({
            "kind": "command"
        });
        let err = parse(&v).unwrap_err();
        assert!(err.contains("command probe needs exec array"));
    }

    #[test]
    fn test_adversarial_malformed() {
        // kind is a number -> missing kind error
        let v = json!({
            "kind": 123,
            "exec": "not an array"
        });
        let err = parse(&v).unwrap_err();
        assert!(err.contains("probe missing kind") || err.contains("kind"));

        // kind is string but exec is wrong type
        let v2 = json!({
            "kind": "command",
            "exec": {}
        });
        let err2 = parse(&v2).unwrap_err();
        assert!(err2.contains("command probe needs exec array"));
    }
}
