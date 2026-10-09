# Burn execution exec-a2e853ebee93

- ts: 2026-10-08T21:05:49Z
- lane: nvidia
- task_id: task-8b77bfe16c1b
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for proxy_for in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 252a52dea4c53740
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22975
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a2e853ebee93"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a2e853ebee93.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_proxy_for {
    use super::proxy_for;
    use std::env;

    /// Helper to temporarily set an environment variable.
    fn with_env<T, F>(key: &str, value: Option<&str>, f: F) -> T
    where
        F: FnOnce() -> T,
    {
        let prev = env::var(key).ok();
        if let Some(v) = value {
            env::set_var(key, v);
        } else {
            env::remove_var(key);
        }
        let res = f();
        // restore original state
        if let Some(v) = prev {
            env::set_var(key, v);
        } else {
            env::remove_var(key);
        }
        res
    }

    #[test]
    fn test_http_proxy_happy() {
        with_env("http_proxy", Some("http://proxy.example.com:8080"), || {
            let url = "http://example.com/";
            let proxy = proxy_for(url);
            assert!(proxy.is_some());
            if let Some(p) = proxy {
                assert_eq!(p.uri().as_str(), "http://proxy.example.com:8080");
            }
        });
    }

    #[test]
    fn test_https_proxy_happy() {
        with_env("https_proxy", Some("https://proxy.example.com:8443"), || {
            let url = "https://example.com/";
            let proxy = proxy_for(url);
            assert!(proxy.is_some());
            if let Some(p) = proxy {
                assert_eq!(p.uri().as_str(), "https://proxy.example.com:8443");
            }
        });
    }

    #[test]
    fn test_no_proxy_bypass() {
        with_env("http_proxy", Some("http://proxy.example.com:8080"), || {
            with_env("no_proxy", Some("example.com"), || {
                let url = "http://example.com/";
                assert_eq!(proxy_for(url), None);
            });
        });
    }

    #[test]
    fn test_empty_proxy_var_returns_none() {
        with_env("http_proxy", Some(""), || {
            let url = "http://example.com/";
            assert_eq!(proxy_for(url), None);
        });
    }

    #[test]
    fn test_invalid_proxy_string_returns_none() {
        with_env("http_proxy", Some("not a url"), || {
            let url = "http://example.com/";
            assert_eq!(proxy_for(url), None);
        });
    }

    #[test]
    fn test_adversarial_env_and_url() {
        // Precedence: lower‑case variable wins over upper‑
