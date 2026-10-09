# Burn execution exec-2268407cd9e0

- ts: 2026-10-08T20:59:04Z
- lane: nvidia
- task_id: task-eff9065cf36f
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for host_of in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 49013abfefe5c81c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15039
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2268407cd9e0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2268407cd9e0.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_host_of {
    use super::host_of;

    #[test]
    fn test_host_of_basic_http() {
        assert_eq!(host_of("http://example.com"), Some("example.com".to_string()));
    }

    #[test]
    fn test_host_of_with_port_and_path() {
        assert_eq!(
            host_of("https://user:pass@example.com:8080/foo/bar?baz"),
            Some("example.com".to_string())
        );
    }

    #[test]
    fn test_host_of_ipv4_literal() {
        assert_eq!(host_of("http://192.168.0.1:9000"), Some("192.168.0.1".to_string()));
    }

    #[test]
    fn test_host_of_missing_scheme_returns_none() {
        assert_eq!(host_of("example.com"), None);
        assert_eq!(host_of("//example.com"), None);
    }

    #[test]
    fn test_host_of_empty_and_just_scheme() {
        assert_eq!(host_of(""), None);
        assert_eq!(host_of("http://"), None);
        assert_eq!(host_of("https://"), None);
    }

    #[test]
    fn test_host_of_adversarial_input() {
        // Multiple :// separators
        assert_eq!(host_of("http://https://example.com"), Some("https".to_string()));
        // Very long input without scheme
        let long = "a".repeat(10_000);
        assert_eq!(host_of(&long), None);
        // Input containing a null byte (valid UTF-8 as \u{0000})
        assert_eq!(
            host_of("http://\u{0000}example.com"),
            Some("\u{0000}example.com".to_string())
        );
    }
}
```
