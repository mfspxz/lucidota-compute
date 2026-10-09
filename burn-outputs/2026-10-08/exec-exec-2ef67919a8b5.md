# Burn execution exec-2ef67919a8b5

- ts: 2026-10-08T20:49:30Z
- lane: nvidia
- task_id: task-1ccc4f0cdb67
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for to_value in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9993d3363a984fc5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22175
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2ef67919a8b5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2ef67919a8b5.txt

## Output excerpt

#[cfg(test)]
mod tests_to_value {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn test_to_value_command() {
        let d = ProbeDef::Command {
            exec: "ls -la".to_string(),
        };
        let v = to_value(&d);
        assert_eq!(v, json!({ "kind": "command", "exec": "ls -la" }));
    }

    #[test]
    fn test_to_value_http_with_body() {
        let d = ProbeDef::Http {
            method: "PUT".to_string(),
            url: "https://api.example.com/resource".to_string(),
            expect_status: 200,
            body_contains: Some("OK".to_string()),
        };
        let v = to_value(&d);
        let mut exp = Map::new();
        exp.insert("status".into(), 200.into());
        exp.insert("body_contains".into(), "OK".into());
        let expected = json!({
            "kind": "http",
            "method": "PUT",
            "url": "https://api.example.com/resource",
            "expect": exp
        });
        assert_eq!(v, expected);
    }

    #[test]
    fn test_to_value_http_without_body() {
        let d = ProbeDef::Http {
            method: "DELETE".to_string(),
            url: "https://api.example.com/resource/1".to_string(),
            expect_status: 204,
            body_contains: None,
        };
        let v = to_value(&d);
        let mut exp = Map::new();
        exp.insert("status".into(), 204.into());
        let expected = json!({
            "kind": "http",
            "method": "DELETE",
            "url": "https://api.example.com/resource/1",
            "expect": exp
        });
        assert_eq!(v, expected);
    }

    #[test]
    fn test_to_value_file_hash_only() {
        let d = ProbeDef::File {
            path: "/etc/passwd".to_string(),
            expect_hash: Some("88e3d9...".to_string()),
            min_size: None,
        };
        let v = to_value(&d);
        let mut exp = Map::new();
        exp.insert("sha256".into(), "88e3d9...".into());
        let expected = json!({
            "kind": "file",
            "path": "/etc/passwd",
            "expect": exp
        });
        assert_eq!(v, expected);
    }

    #[test]
    fn test_to_value_unixsocket_minimal() {
        let d = ProbeDef::UnixSocket {
            path: "/tmp/my.sock".to_string(),
            send: None,
            expect_contains: None,
        };
        let v = to_value(&d);
        let mut o = Map::new();
        o.insert("kind".into(), "unixsocket".into());
        o.insert("path".into(), "/tmp/my.sock".into());
        let expected = Value::Object(o);
        assert_eq!(v, expected);
    }

    #[test]
    fn test_to_value_adversarial_huge_strings() {
        let huge = "X".repeat(50_000);
        let d = ProbeDef::Contract {
            path: huge.clone(),
            expect: vec![
                ("alpha".to_string(), huge.clone()),
                ("beta".to_string(), "short".to_string()),
            ],
        };
        let v = to_value(&d);
        assert_eq!(v["kind"], "cont
