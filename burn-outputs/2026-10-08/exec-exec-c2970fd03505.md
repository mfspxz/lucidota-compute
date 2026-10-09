# Burn execution exec-c2970fd03505

- ts: 2026-10-08T20:30:03Z
- lane: nvidia
- task_id: task-8794ae59106f
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for to_value in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3d28729d52af17e5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17898
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c2970fd03505"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c2970fd03505.txt

## Output excerpt

#[cfg(test)]
mod tests_to_value {
    use super::*;
    use serde_json::json;

    #[test]
    fn test_command_happy() {
        let def = ProbeDef::Command { exec: "ls -la" };
        let val = to_value(&def);
        assert_eq!(val, json!({"kind":"command","exec":"ls -la"}));
    }

    #[test]
    fn test_http_boundary() {
        let def = ProbeDef::Http {
            method: "GET".into(),
            url: "http://example.com".into(),
            expect_status: 200,
            body_contains: None,
        };
        let val = to_value(&def);
        let expected = json!({"kind":"http","method":"GET","url":"http://example.com","expect":{"status":200}});
        assert_eq!(val, expected);
    }

    #[test]
    fn test_file_with_all_options() {
        let def = ProbeDef::File {
            path: "/tmp/file".into(),
            expect_hash: Some("abcd".into()),
            min_size: Some(1024),
        };
        let val = to_value(&def);
        let expected = json!({"kind":"file","path":"/tmp/file","expect":{"sha256":"abcd","min_size":1024}});
        assert_eq!(val, expected);
    }

    #[test]
    fn test_http_empty_body_contains() {
        let def = ProbeDef::Http {
            method: "POST".into(),
            url: "http://x".into(),
            expect_status: 404,
            body_contains: Some("".into()),
        };
        let val = to_value(&def);
        let expected = json!({"kind":"http","method":"POST","url":"http://x","expect":{"status":404,"body_contains":""}});
        assert_eq!(val, expected);
    }

    #[test]
    fn test_unixsocket_minimal() {
        let def = ProbeDef::UnixSocket {
            path: "/tmp/sock".into(),
            send: None,
            expect_contains: None,
        };
        let val = to_value(&def);
        let expected = json!({"kind":"unixsocket","path":"/tmp/sock"});
        assert_eq!(val, expected);
    }

    #[test]
    fn test_command_adversarial() {
        let exec = r#"{"foo":"bar"}"#;
        let def = ProbeDef::Command { exec: exec.into() };
        let val = to_value(&def);
        let expected = json!({"kind":"command","exec":exec});
        assert_eq!(val, expected);
    }
}
