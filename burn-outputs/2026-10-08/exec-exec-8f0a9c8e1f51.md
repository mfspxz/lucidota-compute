# Burn execution exec-8f0a9c8e1f51

- ts: 2026-10-08T20:49:13Z
- lane: nvidia
- task_id: task-45e54b8a45f6
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for host_of in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4fe1424b204cacbc
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11336
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8f0a9c8e1f51"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8f0a9c8e1f51.txt

## Output excerpt

#[cfg(test)]
mod tests_host_of {
    use super::host_of;

    #[test]
    fn test_basic_http() {
        assert_eq!(host_of("http://example.com"), Some("example.com".to_string()));
    }

    #[test]
    fn test_https_with_port_and_path() {
        assert_eq!(
            host_of("https://user:pass@example.com:8080/path/to?query=1"),
            Some("user:pass@example.com".to_string())
        );
    }

    #[test]
    fn test_ipv4_literal() {
        assert_eq!(host_of("http://192.168.0.1:80"), Some("192.168.0.1".to_string()));
    }

    #[test]
    fn test_no_scheme_returns_none() {
        assert_eq!(host_of("example.com"), None);
        assert_eq!(host_of(""), None);
        assert_eq!(host_of("://host"), None);
    }

    #[test]
    fn test_empty_host_after_scheme() {
        assert_eq!(host_of("http:///path"), Some("".to_string()));
        assert_eq!(host_of("http://:"), Some("".to_string()));
    }

    #[test]
    fn test_adversarial_long_input() {
        let long = "http://".to_string() + &"a".repeat(10_000) + ".com/path";
        assert_eq!(host_of(&long), Some("a".repeat(10_000) + ".com"));
    }
}
