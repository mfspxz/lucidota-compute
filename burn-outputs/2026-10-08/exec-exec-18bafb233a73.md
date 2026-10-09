# Burn execution exec-18bafb233a73

- ts: 2026-10-08T20:26:33Z
- lane: nvidia
- task_id: task-2f7ceefadfe0
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for host_of in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5c073634ae34e826
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 8036
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-18bafb233a73"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-18bafb233a73.txt

## Output excerpt

#[cfg(test)]
mod tests_host_of {
    use super::host_of;

    #[test]
    fn happy_path_basic() {
        assert_eq!(host_of("http://example.com/path"), Some("example.com".to_string()));
    }

    #[test]
    fn happy_path_with_port() {
        assert_eq!(host_of("https://user:pass@sub.domain.co.uk:8080/foo?bar=baz"), Some("sub.domain.co.uk".to_string()));
    }

    #[test]
    fn happy_path_ipv6_literal() {
        assert_eq!(host_of("http://[2001:db8::1]:8080/test"), Some("[2001:db8::1]".to_string()));
    }

    #[test]
    fn error_no_scheme() {
        assert_eq!(host_of("example.com"), None);
    }

    #[test]
    fn error_scheme_no_host() {
        assert_eq!(host_of("http://"), None);
        assert_eq!(host_of("https:///path"), None);
    }

    #[test]
    fn adversarial_extra_colons_and_unicode() {
        let long = "a".repeat(10_000);
        let url = format!("http://{}.host:{}/path", long, long);
        // Should not panic and return Some(host) where host is the first segment before first ':'
        assert_eq!(host_of(&url), Some(long.clone()));
    }
}
