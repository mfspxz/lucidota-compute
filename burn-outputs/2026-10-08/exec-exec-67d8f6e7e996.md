# Burn execution exec-67d8f6e7e996

- ts: 2026-10-08T21:05:38Z
- lane: nvidia
- task_id: task-af542923adab
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for parse in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b82b4a24d41c67f9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 10530
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-67d8f6e7e996"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-67d8f6e7e996.txt

## Output excerpt

#[cfg(test)]
mod tests_parse {
    use super::*;
    use serde_json::json;

    #[test]
    fn test_command_happy_path() {
        let v = json!({
            "kind": "command",
            "exec": ["ls", "-l"]
        });
        assert_eq!(
            parse(&v).unwrap(),
            ProbeDef::Command { exec: vec!["ls".to_string(), "-l".to_string()] }
        );
    }

    #[test]
    fn test_http_happy_path_defaults() {
        let v = json!({
            "kind": "http",
            "url": "http://example.com"
        });
        assert_eq!(
            parse(&v).unwrap(),
            ProbeDef::Http {
                method: "GET".to_string(),
                url: "http://example.com".to_string(),
                expect_status: 200,
                body_contains: None
            }
        );
    }

    #[test]
    fn test_file_boundary_with_hash_and_min_size() {
        let v = json!({
            "kind": "file",
            "path": "/etc/passwd",
            "expect": {
                "sha256": "abc123",
                "min_size": 0
            }
        });
        assert_eq!(
            parse(&v).unwrap(),
            ProbeDef::File {
                path: "/etc/passwd".to_string(),
                expect_hash: Some("abc123".to_string()),
                min_size: Some(0)
            }
        );
    }

    #[test]
    fn test_error_missing_kind() {
        let v = json!({ "exec": ["ls"] });
        assert!(parse(&v).is_err());
    }

    #[test]
    fn test_error_command_empty_exec() {
        let v = json!({
            "kind": "command",
            "exec": []
        });
        assert_eq!(
            parse(&v).unwrap_err(),
            "command probe needs non-empty exec"
        );
    }

    #[test]
    fn test_adversarial_malformed_http_url_type() {
        let v = json!({
            "kind": "http",
            "url": 42,
            "method": "POST",
            "expect": { "status": 200 }
        });
        assert!(parse(&v).is_err());
    }
}
