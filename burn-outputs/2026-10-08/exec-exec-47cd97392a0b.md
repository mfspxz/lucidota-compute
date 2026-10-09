# Burn execution exec-47cd97392a0b

- ts: 2026-10-08T20:52:36Z
- lane: nvidia
- task_id: task-35d59e415533
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for host_of in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: cb3dd688b57f814c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18656
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-47cd97392a0b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-47cd97392a0b.txt

## Output excerpt

#[cfg(test)]
mod tests_host_of {
    #[test]
    fn test_basic_http() {
        assert_eq!(host_of("http://example.com"), Some("example.com".to_string()));
    }

    #[test]
    fn test_https_with_port() {
        assert_eq!(host_of("https://sub.domain.co.uk:8080/path"), Some("sub.domain.co.uk".to_string()));
    }

    #[test]
    fn test_ipv4_address() {
        assert_eq!(host_of("http://192.168.0.1:80"), Some("192.168.0.1".to_string()));
    }

    #[test]
    fn test_no_scheme() {
        assert_eq!(host_of("example.com"), None);
    }

    #[test]
    fn test_empty_string() {
        assert_eq!(host_of(""), None);
    }

    #[test]
    fn test_adversarial_extra_colons_and_at() {
        let res = host_of("http://user:pass@example.com:8080");
        assert!(res.is_some());
    }
}
