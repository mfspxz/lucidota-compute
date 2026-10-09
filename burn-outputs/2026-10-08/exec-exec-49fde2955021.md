# Burn execution exec-49fde2955021

- ts: 2026-10-08T20:12:35Z
- lane: nvidia
- task_id: task-16ff4950e71a
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for proxy_for in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1b4f102634edb35a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15183
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-49fde2955021"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-49fde2955021.txt

## Output excerpt

#[cfg(test)]
mod tests_proxy_for {
    use super::proxy_for;
    use ureq::Proxy;
    use std::env;

    /// Helper to temporarily set/un-set an environment variable.
    fn with_env<T, F>(key: &str, val: Option<&str>, f: F) -> T
    where
        F: FnOnce() -> T,
    {
        let prev = env::var(key).ok();
        match val {
            Some(v) => env::set_var(key, v),
            None => env::remove_var(key),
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
    fn test_https_proxy_env() {
        with_env("https_proxy", Some("http://proxy.example:8080"), || {
            let p = proxy_for("https://example.com");
            assert!(p.is_some());
            let proxy = p.unwrap();
            assert_eq!(proxy.uri().as_str(), "http://proxy.example:8080");
        });
    }

    #[test]
    fn test_http_proxy_env_uppercase() {
        with_env("HTTP_PROXY", Some("http://proxy2.example:3128"), || {
            let p = proxy_for("http://example.com");
            assert!(p.is_some());
            let proxy = p.unwrap();
            assert_eq!(proxy.uri().as_str(), "http://proxy2.example:3128");
        });
    }

    #[test]
    fn test_no_proxy_match_returns_none() {
        with_env("http_proxy", Some("http://proxy.example:8080"), || {
            with_env("no_proxy", Some("example.com"), || {
                let p = proxy_for("http://example.com");
                assert_eq!(p, None);
            });
        });
    }

    #[test]
    fn test_empty_proxy_var_returns_none() {
        with_env("http_proxy", Some(""), || {
            let p = proxy_for("http://example.com");
            assert_eq!(p, None);
        });
    }

    #[test]
    fn test_invalid_proxy_url_returns_none() {
        with_env("http_proxy", Some("not a url"), || {
            let p = proxy_for("http://example.com");
            assert_eq!(p, None);
        });
    }

    #[test]
    fn test_adversarial_url_with_newlines_and_spaces() {
        with_env("http_proxy", Some("http://proxy.example:8080"), || {
            let url = "http://example.com\n\t\r"; // malformed but should not panic
            let p = proxy_for(url);
            assert!(p.is_some());
            let proxy = p.unwrap();
            assert_eq!(proxy.uri().as_str(), "http://proxy.example:8080");
        });
    }
}
