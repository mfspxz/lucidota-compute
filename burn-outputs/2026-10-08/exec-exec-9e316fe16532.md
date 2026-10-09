# Burn execution exec-9e316fe16532

- ts: 2026-10-08T20:23:27Z
- lane: nvidia
- task_id: task-47c7abf72f42
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for host_of in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 593c9c41cab49e60
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15406
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9e316fe16532"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9e316fe16532.txt

## Output excerpt

#[cfg(test)]
mod tests_host_of {
    use super::host_of;

    #[test]
    fn test_basic_host() {
        assert_eq!(host_of("http://example.com"), Some("example.com".to_string()));
    }

    #[test]
    fn test_host_with_port_and_path() {
        assert_eq!(
            host_of("https://sub.domain.co.uk:8080/path/to/resource"),
            Some("sub.domain.co.uk".to_string())
        );
    }

    #[test]
    fn test_ipv4_address() {
        assert_eq!(host_of("http://192.168.1.1:80"), Some("192.168.1.1".to_string()));
    }

    #[test]
    fn test_missing_scheme_returns_none() {
        assert_eq!(host_of("example.com"), None);
    }

    #[test]
    fn test_empty_after_scheme_returns_none() {
        assert_eq!(host_of("http://"), None);
    }

    #[test]
    fn test_adversarial_malformed_input() {
        // Multiple :// separators
        assert_eq!(host_of("http://://host"), Some("".to_string()));
        // Userinfo in URL
        assert_eq!(host_of("http://user:pass@example.com"), Some("user".to_string()));
        // Very long string with many colons
        let long = "http://".to_string() + &":".repeat(10_000) + "host";
        assert_eq!(host_of(&long), Some("".to_string()));
    }
}
