# Burn execution exec-f619bbd6228e

- ts: 2026-10-08T20:36:26Z
- lane: nvidia
- task_id: task-ba5fbb3d9663
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for host_of in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 80b4a0a1b770709e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19905
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f619bbd6228e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f619bbd6228e.txt

## Output excerpt

#[cfg(test)]
mod tests_host_of {
    use super::host_of;

    #[test]
    fn test_basic_http() {
        assert_eq!(host_of("http://example.com"), Some("example.com".to_string()));
        // Deterministic check: scheme stripped and host extracted.
    }

    #[test]
    fn test_https_with_port() {
        assert_eq!(host_of("https://example.com:8080/path"), Some("example.com".to_string()));
        // Deterministic check: port and path ignored.
    }

    #[test]
    fn test_host_with_userinfo() {
        assert_eq!(host_of("http://user:pass@example.com"), Some("example.com".to_string()));
        // Deterministic check: userinfo stripped.
    }

    #[test]
    fn test_no_scheme_returns_none() {
        assert_eq!(host_of("example.com"), None);
        // Deterministic check: missing :// yields None.
    }

    #[test]
    fn test_empty_input() {
        assert_eq!(host_of(""), None);
        // Deterministic check: empty string yields None.
    }

    #[test]
    fn test_adversarial_double_slash() {
        assert_eq!(host_of("://"), Some("".to_string()));
        // Deterministic check: malformed scheme yields empty host; consider rejecting.
    }
}
