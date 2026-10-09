# Burn execution exec-ea91d7a7537d

- ts: 2026-10-08T20:12:52Z
- lane: nvidia
- task_id: task-8a2b4eb4ea71
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for to_value in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 19df1bab6a34e6a3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27041
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ea91d7a7537d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ea91d7a7537d.txt

## Output excerpt

#[cfg(test)]
mod tests_to_value {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn test_command_to_value() {
        let def = ProbeDef::Command {
            exec: "echo hello".to_string(),
        };
        let val = to_value(&def);
        assert_eq!(val, json!({ "kind": "command", "exec": "echo hello" }));
    }

    #[test]
    fn test_http_to_value_with_body_contains() {
        let def = ProbeDef::Http {
            method: "POST".to_string(),
            url: "https://example.com/upload".to_string(),
            expect_status: 201,
            body_contains: Some("OK".to_string()),
        };
        let val = to_value(&def);
        let mut exp = Map::new();
        exp.insert("status".into(), 201.into());
        exp.insert("body_contains".into(), "OK".into());
        let expected = json!({
            "kind": "http",
            "method": "POST",
            "url": "https://example.com/upload",
            "expect": exp
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_file_to_value_with_hash_and_min_size() {
        let def = ProbeDef::File {
            path: "/var/log/app.log".to_string(),
            expect_hash: Some("e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855".to_string()),
            min_size: Some(4096),
        };
        let val = to_value(&def);
        let mut exp = Map::new();
        exp.insert("sha256".into(), json!("e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"));
        exp.insert("min_size".into(), 4096.into());
        let expected = json!({
            "kind": "file",
            "path": "/var/log/app.log",
            "expect": exp
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_http_to_value_without_body_contains() {
        let def = ProbeDef::Http {
            method: "GET".to_string(),
            url: "http://example.com".to_string(),
            expect_status: 404,
            body_contains: None,
        };
        let val = to_value(&def);
        let mut exp = Map::new();
        exp.insert("status".into(), 404.into());
        let expected = json!({
            "kind": "http",
            "method": "GET",
            "url": "http://example.com",
            "expect": exp
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_unixsocket_to_value_minimal() {
        let def = ProbeDef::UnixSocket {
            path: "/tmp/mysock".to_string(),
            send: None
