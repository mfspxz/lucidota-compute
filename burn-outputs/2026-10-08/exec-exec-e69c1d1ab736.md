# Burn execution exec-e69c1d1ab736

- ts: 2026-10-08T20:43:09Z
- lane: nvidia
- task_id: task-0d001bd0fd3b
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for parse in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d54ab385a60e45d0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 30218
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e69c1d1ab736"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e69c1d1ab736.txt

## Output excerpt

#[cfg(test)]
mod tests_parse {
    use super::*;
    use serde_json::json;

    #[test]
    fn test_command_probe_happy_single_arg() {
        let v = json!({
            "kind": "command",
            "exec": ["ls", "-l"]
        });
        let probe = parse(&v).expect("should parse command probe");
        assert_eq!(
            probe,
            ProbeDef::Command {
                exec: vec!["ls".to_string(), "-l".to_string()]
            }
        );
    }

    #[test]
    fn test_http_probe_happy_defaults() {
        let v = json!({
            "kind": "http",
            "url": "https://example.com"
        });
        let probe = parse(&v).expect("should parse http probe");
        assert_eq!(
            probe,
            ProbeDef::Http {
                method: "GET".to_string(),
                url: "https://example.com".to_string(),
                expect_status: 200,
                body_contains: None
            }
        );
    }

    #[test]
    fn test_file_probe_happy_with_hash_and_min_size() {
        let v = json!({
            "kind": "file",
            "path": "/tmp/file.txt",
            "expect": {
                "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
                "min_size": 1024
            }
        });
        let probe = parse(&v).expect("should parse file probe");
        assert_eq!(
            probe,
            ProbeDef::File {
                path: "/tmp/file.txt".to_string(),
                expect_hash: Some("e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855".to_string()),
                min_size: Some(1024)
            }
        );
    }

    #[test]
    fn test_unixsocket_probe_boundary_empty_fields() {
        let v = json!({
            "kind": "unixsocket",
            "path": "/var/run/mysock",
            "send": "",
            "expect": {
                "contains": ""
            }
        });
        let probe = parse(&v).expect("should parse unixsocket probe");
        assert_eq!(
            probe,
            ProbeDef::UnixSocket {
                path: "/var/run/mysock".to_string(),
                send: Some("".to_string()),
                expect_contains: Some("".to_string())
            }
        );
    }

    #[test]
    fn test_shell_probe_boundary_whitespace_script() {
        let v = json!({
            "kind": "shell",
            "script": "   echo hello   "
        });
        let probe = parse(&v).expect("should parse shell probe");
        assert_eq!(
            probe,
            ProbeDef::Script {
                script: "   echo hello   ".to_string()
            }
        );
    }

    #[test]
    fn test_error_command_missing_exec() {
        let v = json!({
            "kind": "command"
        });
        let err = parse(&v).expect_err("should error on missing exec");
        assert_eq!(err, "command probe needs exec array");
    }

    #[test]
    fn test_error_http_missing_url() {
        let v = json!({
       
