# Burn execution exec-f149f092f20e

- ts: 2026-10-08T21:12:14Z
- lane: nvidia
- task_id: task-22fafb807be7
- kind: testgen_rs (round 16)
- objective: generate 6 unit tests for proxy_for in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 130a7dc0047b476d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15181
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f149f092f20e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f149f092f20e.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_proxy_for {
    use super::*;
    use ureq::Proxy;

    struct EnvGuard(&'static str);
    impl Drop for EnvGuard {
        fn drop(&mut self) {
            std::env::remove_var(self.0);
        }
    }
    fn set_env(key: &str, val: &str) -> EnvGuard {
        std::env::set_var(key, val);
        EnvGuard(key)
    }

    #[test]
    fn test_http_proxy_happy() {
        let _g = set_env("http_proxy", "http://proxy.example:8080");
        assert_eq!(
            proxy_for("http://example.com"),
            Some(Proxy::new("http://proxy.example:8080").unwrap())
        );
    }

    #[test]
    fn test_https_proxy_happy() {
        let _g = set_env("https_proxy", "http://proxy.example:8080");
        assert_eq!(
            proxy_for("https://example.com"),
            Some(Proxy::new("http://proxy.example:8080").unwrap())
        );
    }

    #[test]
    fn test_proxy_uppercase_fallback() {
        std::env::remove_var("http_proxy");
        let _g = set_env("HTTP_PROXY", "http://proxy.up:3128");
        assert_eq!(
            proxy_for("http://example.com"),
            Some(Proxy::new("http://proxy.up:3128").unwrap())
        );
    }

    #[test]
    fn test_no_proxy_exact_match() {
        let _g1 = set_env("http_proxy", "http://proxy");
        let _g2 = set_env("no_proxy", "example.com");
        assert_eq!(proxy_for("http://example.com"), None);
    }

    #[test]
    fn test_no_proxy_suffix_match() {
        let _g1 = set_env("http_proxy", "http://proxy");
        let _g2 = set_env("no_proxy", ".example.com");
        assert_eq!(proxy_for("http://sub.example.com"), None);
    }

    #[test]
    fn test_adversarial_malformed_env_and_injection() {
        // Invalid proxy value should cause Proxy::new to fail -> None
        let _g1 = set_env("http_proxy", "http://proxy\nrm -rf /");
        assert_eq!(proxy_for("http://example.com"), None);

        // Empty no_proxy patterns should be ignored, not panic
        let _g2 = set_env("http_proxy", "http://proxy.ok");
        let _g3 = set_env("no_proxy", ",,");
        assert_eq!(
            proxy_for("http://example.com"),
            Some(Proxy::new("http://proxy.ok").unwrap())
        );
    }
}
```
