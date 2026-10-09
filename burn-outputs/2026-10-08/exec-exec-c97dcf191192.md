# Burn execution exec-c97dcf191192

- ts: 2026-10-08T21:08:49Z
- lane: nvidia
- task_id: task-0486831a18ad
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for host_of in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d8cdbd4fc622ff16
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 8705
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c97dcf191192"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c97dcf191192.txt

## Output excerpt

#[cfg(test)]
mod tests_host_of {
    use super::host_of;

    #[test]
    fn test_basic_http() {
        assert_eq!(host_of("http://example.com/path"), Some("example.com".to_string()));
    }

    #[test]
    fn test_https_with_port() {
        assert_eq!(host_of("https://sub.domain.org:8080"), Some("sub.domain.org".to_string()));
    }

    #[test]
    fn test_ipv4_address() {
        assert_eq!(host_of("http://192.168.0.1:9000/foo"), Some("192.168.0.1".to_string()));
    }

    #[test]
    fn test_missing_scheme_returns_none() {
        assert_eq!(host_of("example.com"), None);
    }

    #[test]
    fn test_empty_string_returns_none() {
        assert_eq!(host_of(""), None);
    }

    #[test]
    fn test_adversarial_input_with_userinfo() {
        // Contains userinfo; host_of splits naively and returns the user part.
        assert_eq!(host_of("http://user:pass@example.com:80"), Some("user".to_string()));
    }
}
