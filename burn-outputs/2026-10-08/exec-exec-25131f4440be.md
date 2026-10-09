# Burn execution exec-25131f4440be

- ts: 2026-10-08T20:52:34Z
- lane: nvidia
- task_id: task-af1bc1fa47f6
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for parse in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: bd3a619b1fd36310
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12852
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-25131f4440be"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-25131f4440be.txt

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
        assert_eq!(
            parse(&v).unwrap(),
            ProbeDef::Command {
                exec: vec!["ls".to_string(), "-l".to_string()]
            }
        );
    }

    #[test]
    fn test_parse_http_happy() {
        let v = json!({
            "kind": "http",
            "url": "http://example.com",
            "method": "POST",
            "expect": {
                "status": 201,
                "body_contains": "OK"
            }
        });
        assert_eq!(
            parse(&v).unwrap(),
            ProbeDef::Http {
                method: "POST".to_string(),
                url: "http://example.com".to_string(),
                expect_status: 201,
                body_contains: Some("OK".to_string())
            }
        );
    }

    #[test]
    fn test_parse_shell_happy() {
        let v = json!({
            "kind": "shell",
            "script": "echo hello"
        });
        assert_eq!(
            parse(&v).unwrap(),
            ProbeDef::Shell {
                script: "echo hello".to_string()
            }
        );
    }

    #[test]
    fn test_parse_file_boundary() {
        let v = json!({
            "kind": "file",
            "path": "/tmp/test",
            "expect": {
                "sha256": "abcd1234",
                "min_size": 0
            }
        });
        assert_eq!(
            parse(&v).unwrap(),
            ProbeDef::File {
                path: "/tmp/test".to_string(),
                expect_hash: Some("abcd1234".to_string()),
                min_size: Some(0)
            }
        );
    }

    #[test]
    fn test_parse_unixsocket_boundary() {
        let v = json!({
            "kind": "unixsocket",
            "path": "/var/run/sock",
            "send": "init",
            "expect": {
                "contains": "ready"
            }
        });
        assert_eq!(
            parse(&v).unwrap(),
            ProbeDef::UnixSocket {
                path: "/var/run/sock".to_string(),
                send: Some("init".to_string()),
                expect_contains: Some("ready".to_string())
            }
        );
    }

    #[test]
    fn test_parse_command_missing_exec() {
        let v = json!({
            "kind": "command"
        });
        assert!(parse(&v).is_err());
    }

    #[test]
    fn test_parse_http_invalid_expect_status_type() {
        let v = json!({
            "kind": "http",
            "url": "http://example.com",
            "expect": {
                "status": "not-a-number"
            }
        });
        assert!(parse(&v).is_err());
    }

    #[test]
    fn test_parse_adversarial_exec_non_string() {
        let v = json!({
            "kind": "command",
            "exec": [42, true, null]
        });
        assert!(parse(&v).is_e
