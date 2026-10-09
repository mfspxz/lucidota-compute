# Burn execution exec-e7a918070a41

- ts: 2026-10-08T20:29:47Z
- lane: nvidia
- task_id: task-090426f63911
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for host_of in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a77bf2dc5ff6d931
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 8674
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e7a918070a41"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e7a918070a41.txt

## Output excerpt

#[cfg(test)]
mod tests_host_of {
    use super::host_of;

    #[test]
    fn test_basic_http() {
        assert_eq!(host_of("http://example.com/path"), Some("example.com".to_string()));
    }

    #[test]
    fn test_https_with_port_and_userinfo() {
        assert_eq!(
            host_of("https://user:pass@sub.domain.co.uk:8080/"),
            Some("sub.domain.co.uk".to_string())
        );
    }

    #[test]
    fn test_ipv4_literal() {
        assert_eq!(host_of("http://192.168.1.1:80"), Some("192.168.1.1".to_string()));
    }

    #[test]
    fn test_missing_scheme_returns_none() {
        assert_eq!(host_of("example.com"), None);
    }

    #[test]
    fn test_empty_input_returns_none() {
        assert_eq!(host_of(""), None);
    }

    #[test]
    fn test_adversarial_input() {
        // multiple slashes after scheme
        assert_eq!(host_of("http://////example.com"), Some("example.com".to_string()));
        // extremely long host label
        let long = "a".repeat(10_000);
        let url = format!("http://{}/", long);
        assert_eq!(host_of(&url), Some(long));
    }
}
