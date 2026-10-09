# Burn execution exec-a7bd9081838f

- ts: 2026-10-08T20:20:18Z
- lane: nvidia
- task_id: task-829100d8fc3b
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for host_of in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8f8178eb60a2fb6c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19572
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a7bd9081838f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a7bd9081838f.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_host_of {
    use super::host_of;

    #[test]
    fn test_host_of_simple_http() {
        assert_eq!(host_of("http://example.com/path"), Some("example.com".to_string()));
    }

    #[test]
    fn test_host_of_https_with_port() {
        assert_eq!(host_of("https://example.com:8080"), Some("example.com".to_string()));
    }

    #[test]
    fn test_host_of_protocol_less_slash() {
        // Input like "://host" should yield the host part after the scheme separator.
        assert_eq!(host_of("://host.example.com"), Some("host.example.com".to_string()));
    }

    #[test]
    fn test_host_of_missing_scheme() {
        assert_eq!(host_of("example.com"), None);
    }

    #[test]
    fn test_host_of_empty_string() {
        assert_eq!(host_of(""), None);
    }

    #[test]
    fn test_host_of_adversarial_long_and_weird() {
        // Build a very long string containing many scheme separators and Unicode.
        let mut s = String::with_capacity(10_000);
        for _ in 0..1_000 {
            s.push_str("http://");
        }
        s.push_str("😀.☯️.com");
        // The function should not panic; we just call it and ignore the result.
        let _ = host_of(&s);
        // Additional check: a string with only separators should return None.
        assert_eq!(host_of("://://"), None);
    }
}
```
