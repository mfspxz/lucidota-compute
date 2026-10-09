# Burn execution exec-e8bc1ad3355a

- ts: 2026-10-08T21:02:37Z
- lane: nvidia
- task_id: task-60eefa34d46d
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for to_value in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7be71c69bd7e1cc0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25827
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e8bc1ad3355a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e8bc1ad3355a.txt

## Output excerpt

#[cfg(test)]
mod tests_to_value {
    use super::*;
    use serde_json::{json, Value};

    #[test]
    fn test_command_happy() {
        let def = ProbeDef::Command { exec: "echo hello".into() };
        let val = to_value(&def);
        let expected = json!({"kind":"command","exec":"echo hello"});
        assert_eq!(val, expected);
    }

    #[test]
    fn test_http_minimal() {
        let def = ProbeDef::Http {
            method: "POST".into(),
            url: "https://api.example.com".into(),
            expect_status: 201,
            body_contains: None,
        };
        let val = to_value(&def);
        let expected = json!({
            "kind":"http",
            "method":"POST",
            "url":"https://api.example.com",
            "expect":{"status":201}
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_file_boundary() {
        let def = ProbeDef::File {
            path: "/var/log/app.log".into(),
            expect_hash: None,
            min_size: Some(0),
        };
        let val = to_value(&def);
        let expected = json!({
            "kind":"file",
            "path":"/var/log/app.log",
            "expect":{"min_size":0}
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_http_body_contains_empty() {
        let def = ProbeDef::Http {
            method: "GET".into(),
            url: "http://example.com".into(),
            expect_status: 200,
            body_contains: Some("".into()),
        };
        let val = to_value(&def);
        let expected = json!({
            "kind":"http",
            "method":"GET",
            "url":"http://example.com",
            "expect":{"status":200,"body_contains":""}
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_unixsocket_missing_optional() {
        let def = ProbeDef::UnixSocket {
            path: "/tmp/sock".into(),
            send: None,
            expect_contains: None,
        };
        let val = to_value(&def);
        let expected = json!({
            "kind":"unixsocket",
            "path":"/tmp/sock"
        });
        assert_eq!(val, expected);
    }

    #[test]
    fn test_contract_adversarial_large
