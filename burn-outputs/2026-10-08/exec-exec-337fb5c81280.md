# Burn execution exec-337fb5c81280

- ts: 2026-10-08T20:33:14Z
- lane: nvidia
- task_id: task-534e6eb56ec9
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for proxy_for in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 99a44d46aa7afe02
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20285
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-337fb5c81280"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-337fb5c81280.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_proxy_for {
    use super::proxy_for;
    use std::env;

    /// Helper to set an environment variable for the duration of a closure.
    fn with_env<T, F>(var: &str, val: &str, f: F)
    where
        F: FnOnce(),
    {
        env::set_var(var, val);
        let _ = std::panic::catch_unwind(|| f());
        env::remove_var(var);
    }

    #[test]
    fn test_https_proxy_returns_some() {
        with_env("https_proxy", "http://proxy.example:3128", || {
            let res = proxy_for("https://example.com");
            assert!(res.is_some(), "expected Some for HTTPS URL with proxy set");
        });
    }

    #[test]
    fn test_http_proxy_fallback_to_uppercase() {
        with_env("HTTP_PROXY", "http://proxy.example:3128", || {
            // Ensure lower‑case var is not present
            env::remove_var("http_proxy");
            let res = proxy_for("http://example.com");
            assert!(res.is_some(), "expected Some from uppercase HTTP_PROXY");
        });
    }

    #[test]
    fn test_no_proxy_match_returns_none() {
        with_env("http_proxy", "http://proxy.example:3128", || {
            with_env("no_proxy", ".example.com", || {
                let res = proxy_for("http://example.com");
                assert!(res.is_none(), "expected None due to no_proxy match");
            });
        });
    }

    #[test]
    fn test_empty_proxy_var_returns_none() {
        with_env("http_proxy", "", || {
            let res = proxy_for("http://example.com");
            assert!(res.is_none(), "empty proxy variable should yield None");
        });
    }

    #[test]
    fn test_invalid_proxy_string_returns_none() {
        with_env("http_proxy", "not a valid proxy", || {
            let res = proxy_for("http://example.com");
            assert!(res.is_none(), "
