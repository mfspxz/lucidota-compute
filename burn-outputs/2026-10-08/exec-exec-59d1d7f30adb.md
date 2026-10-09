# Burn execution exec-59d1d7f30adb

- ts: 2026-10-08T20:39:30Z
- lane: nvidia
- task_id: task-33439d98a182
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for host_of in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5d7205d4088837a8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 9498
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-59d1d7f30adb"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-59d1d7f30adb.txt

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
            host_of("https://sub.domain.com:8080/path/to?query=1"),
            Some("sub.domain.com".to_string())
        );
    }

    #[test]
    fn test_host_of_localhost() {
        assert_eq!(host_of("http://localhost"), Some("localhost".to_string()));
    }

    #[test]
    fn test_host_of_empty_string() {
        assert_eq!(host_of(""), None);
    }

    #[test]
    fn test_host_of_no_scheme() {
        assert_eq!(host_of("example.com"), None);
    }

    #[test]
    fn test_host_of_adversarial_input() {
        let url = format!("http://{}.example.com", "a".repeat(10_000));
        let result = std::panic::catch_unwind(|| host_of(&url));
        assert!(result.is_ok());
    }
}
