# Burn execution exec-f3ba2bca735b

- ts: 2026-10-08T20:55:48Z
- lane: nvidia
- task_id: task-96f57f42cdf5
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for host_of in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 868bec39fb538958
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15083
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f3ba2bca735b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f3ba2bca735b.txt

## Output excerpt

#[cfg(test)]
mod tests_host_of {
    use super::host_of;

    #[test]
    fn test_basic_http() {
        assert_eq!(host_of("http://example.com"), Some("example.com".to_string()));
    }

    #[test]
    fn test_https_with_port() {
        assert_eq!(
            host_of("https://sub.domain.org:8080/path"),
            Some("sub.domain.org".to_string())
        );
    }

    #[test]
    fn test_ipv4_address() {
        assert_eq!(host_of("http://192.168.0.1:9000"), Some("192.168.0.1".to_string()));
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
    fn test_adversarial_input_does_not_panic() {
        let inputs = vec![
            ":///",
            "http://",
            "https://:80",
            "http:///path",
            "http://:",
            "http://..",
            "http://././",
        ];
        for s in inputs {
            let _ = host_of(s); // should not panic
        }
    }
}
