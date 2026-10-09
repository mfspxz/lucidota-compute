# Burn execution exec-b31f3c1bbba7

- ts: 2026-10-08T21:05:41Z
- lane: nvidia
- task_id: task-d28d766128d4
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for host_of in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a082e8bcb1c9d0f0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17635
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b31f3c1bbba7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b31f3c1bbba7.txt

## Output excerpt

#[cfg(test)]
mod tests_host_of {
    use super::host_of;

    #[test]
    fn test_basic_host() {
        assert_eq!(host_of("http://example.com"), Some("example.com".to_string()));
    }

    #[test]
    fn test_host_with_port() {
        assert_eq!(host_of("https://user:pass@example.com:8080/path"), Some("example.com".to_string()));
    }

    #[test]
    fn test_host_ipv4_with_port() {
        assert_eq!(host_of("http://192.168.1.1:80"), Some("192.168.1.1".to_string()));
    }

    #[test]
    fn test_no_scheme_returns_none() {
        assert_eq!(host_of("example.com"), None);
    }

    #[test]
    fn test_empty_authority_returns_empty_string() {
        assert_eq!(host_of("http://"), Some("".to_string()));
    }

    #[test]
    fn test_adversarial_input_does_not_panic() {
        let weird = "http://✈️☕️.com:80/";
        let res = host_of(weird);
        assert!(res.is_some() || res.is_none());

        let long = "http://".to_string() + &"a".repeat(10_000) + ".com";
        let res2 = host_of(&long);
        assert!(res2.is_some() || res2.is_none());
    }
}
