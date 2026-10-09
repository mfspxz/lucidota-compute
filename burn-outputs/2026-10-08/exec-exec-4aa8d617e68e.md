# Burn execution exec-4aa8d617e68e

- ts: 2026-10-08T20:12:28Z
- lane: nvidia
- task_id: task-78e672219440
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for host_of in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f8d9c33112285931
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 9840
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4aa8d617e68e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4aa8d617e68e.txt

## Output excerpt

#[cfg(test)]
mod tests_host_of {
    use super::host_of;

    #[test]
    fn test_host_of_basic_http() {
        assert_eq!(host_of("http://example.com"), Some("example.com".to_string()));
    }

    #[test]
    fn test_host_of_https_with_port_and_path() {
        assert_eq!(
            host_of("https://example.com:8080/path/to/resource"),
            Some("example.com".to_string())
        );
    }

    #[test]
    fn test_host_of_ipv4_address() {
        assert_eq!(host_of("http://192.168.0.1:8080"), Some("192.168.0.1".to_string()));
    }

    #[test]
    fn test_host_of_missing_scheme() {
        assert_eq!(host_of("example.com"), None);
    }

    #[test]
    fn test_host_of_empty_input() {
        assert_eq!(host_of(""), None);
    }

    #[test]
    fn test_host_of_adversarial_userinfo() {
        // Malformed URL with userinfo; host_of should not panic and returns a value.
        let result = host_of("http://user:pass@example.com:8080");
        assert_eq!(result, Some("user".to_string()));
    }
}
