# Burn execution exec-dfa2747d5327

- ts: 2026-10-08T20:39:40Z
- lane: nvidia
- task_id: task-ca93de9067f3
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for to_value in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c5c5b2e7abafe334
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13062
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-dfa2747d5327"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-dfa2747d5327.txt

## Output excerpt

#[cfg(test)]
mod tests_to_value {
    use super::*;
    use serde_json::Value;

    #[test]
    fn test_to_value_command() {
        let d = ProbeDef::Command {
            exec: "echo hello".to_string(),
        };
        let v = to_value(&d);
        assert_eq!(v["kind"], Value::String("command".into()));
        assert_eq!(v["exec"], Value::String("echo hello".into()));
    }

    #[test]
    fn test_to_value_http_boundary() {
        // with body_contains
        let d1 = ProbeDef::Http {
            method: "GET".to_string(),
            url: "http://example.com".to_string(),
            expect_status: 200,
            body_contains: Some("OK".to_string()),
        };
        let v1 = to_value(&d1);
        assert_eq!(v1["kind"], Value::String("http".into()));
        assert_eq!(v1["method"], Value::String("GET".into()));
        assert_eq!(v1["url"], Value::String("http://example.com".into()));
        assert_eq!(v1["expect"]["status"], Value::Number(200.into()));
        assert_eq!(v1["expect"]["body_contains"], Value::String("OK".into()));

        // without body_contains
        let d2 = ProbeDef::Http {
            method: "POST".to_string(),
            url: "http://test".to_string(),
            expect_status: 404,
            body_contains: None,
        };
        let v2 = to_value(&d2);
        assert_eq!(v2["expect"].as_object().unwrap().len(), 1);
        assert_eq!(v2["expect"]["status"], Value::Number(404.into()));
        assert!(!v2["expect"].as_object().unwrap().contains_key("body_contains"));
    }

    #[test]
    fn test_to_value_file_boundary() {
        // with both fields
        let d1 = ProbeDef::File {
            path: "/tmp/file".to_string(),
            expect_hash: Some("abcd1234".to_string()),
            min_size: Some(1024),
        };
        let v1 = to_value(&d1);
        assert_eq!(v1["kind"], Value::String("file".into()));
        assert_eq!(v1["path"], Value::String("/tmp/file".into()));
        assert_eq!(v1["expect"]["sha256"], Value::String("abcd1234".into()));
        assert_eq!(v1["expect"]["min_size"], Value::Number(1024.into()));

        // with none
        let d2 = ProbeDef::File {
            path: "/tmp/empty".to_string(),
            expect_hash: None,
            min_size: None,
        };
        let v2 = to_value(&d2);
        assert_eq!(v2["expect"].as_object().unwrap().len(), 0);
    }

    #[test]
    fn test_to_value_unixsocket_boundary() {
        // with send and expect_contains
        let d1 = ProbeDef::UnixSocket {
            path: "/var/run/sock".to_string(),
            send: Some("ping".to_string()),
            expect_contains: Some("pong".to_string()),
        };
        let v1 = to_value(&d1);
        assert_eq!(v1["kind"], Value::String("unixsocket".into()));
        assert_eq!(v1["path"], Value::String("/var/run/sock".into()));
        assert_eq!(v1["send"], Value::String("ping".into()));
        assert_eq!(v1["expect"]["contains"], Value::String("pong".into()));

   
