# Burn execution exec-481a1d0c71be

- ts: 2026-10-08T20:59:16Z
- lane: nvidia
- task_id: task-fd763361d0a3
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for parse in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 414a98cfb9f4cdbe
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22570
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-481a1d0c71be"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-481a1d0c71be.txt

## Output excerpt

#[cfg(test)]
mod tests_parse {
    use super::*;
    use serde_json::json;

    #[test]
    fn test_parse_command_happy() {
        let v = json!({
            "kind": "command",
            "exec": ["ls"]
        });
        assert!(matches!(parse(&v), Ok(ProbeDef::Command { exec }) if exec == vec!["ls"]));
    }

    #[test]
    fn test_parse_http_happy_with_options() {
        let v = json!({
            "kind": "http",
            "url": "https://example.com",
            "method": "POST",
            "expect": { "status": 201 }
        });
        assert!(matches!(
            parse(&v),
            Ok(ProbeDef::Http { method, url, expect_status, body_contains }) if
                method == "POST" &&
                url == "https://example.com" &&
                expect_status == 201 &&
                body_contains.is_none()
        ));
    }

    #[test]
    fn test_parse_shell_happy() {
        let v = json!({
            "kind": "shell",
            "script": "echo hello"
        });
        assert!(matches!(parse(&v), Ok(ProbeDef::Shell { script }) if script == "echo hello"));
    }

    #[test]
    fn test_parse_missing_kind() {
        let v = json!({});
        assert!(matches!(parse(&v), Err(e) if e == "probe missing kind"));
    }

    #[test]
    fn test_parse_command_exec_not_array() {
        let v = json!({
            "kind": "command",
            "exec": "not-an-array"
        });
        assert!(matches!(parse(&v), Err(e) if e == "command probe needs exec array"));
    }

    #[test]
    fn test_parse_unixsocket_path_not_string() {
        let v = json!({
            "kind": "unixsocket",
            "path": 42,
            "send": "hi",
            "expect": { "contains": "ok" }
        });
        assert!(matches!(parse(&v), Err(e) if e == "unixsocket probe needs path"));
    }
}
