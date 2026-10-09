# Burn execution exec-c69835a5b7d7

- ts: 2026-10-08T20:46:14Z
- lane: nvidia
- task_id: task-789983cd3c9e
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for host_of in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5af4e2a528e6010e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26243
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c69835a5b7d7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c69835a5b7d7.txt

## Output excerpt

Internal reasoning: Need six tests for host_of: three happy/path cases (basic http, https with port/path, subdomain with port), two error cases (no scheme, empty string), one adversarial case (many :// separators). Use standard assertions.

[BEGIN TEST MODULE]
```rust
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
            host_of("https://example.com:8080/path/to?query=1"),
            Some("example.com".to_string())
        );
    }

    #[test]
    fn test_host_of_subdomain_and_port() {
        assert_eq!(host_of("http://sub.example.com:80"), Some("sub.example.com".to_string()));
    }

    #[test]
    fn test_host_of_no_scheme_returns_none() {
        assert_eq!(host_of("example.com"), None);
    }

    #[test]
    fn test_host_of_empty_string_returns_none() {
        assert_eq!(host_of(""), None);
    }

    #[test]
    fn test_host_of_adversarial_many_schemes() {
        let url = "http://://example.com://extra";
        assert_eq!(host_of(url), Some("".to_string()));
    }
}
```
[END TEST MODULE]
