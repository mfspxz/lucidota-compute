# Burn execution exec-38a3f88e5a61

- ts: 2026-10-08T20:52:37Z
- lane: nvidia
- task_id: task-d9de028b2cb4
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for proxy_for in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 70c859496432b2af
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17437
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-38a3f88e5a61"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-38a3f88e5a61.txt

## Output excerpt

#[cfg(test)]
mod tests_proxy_for {
    use super::{proxy_for, host_of};
    use std::env;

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
        if let Some(v) = prev {
            env::set_var(key, v);
        } else {
            env::remove_var(key);
        }
        res
    }

    #[test]
    fn test_proxy_for_https_with_proxy() {
        with_env("https_proxy", Some("http://proxy.example:8080"), || {
            let opt = proxy_for("https://example.com");
            assert!(opt.is_some());
        });
    }

    #[test]
    fn test_proxy_for_http_missing_proxy_returns_none() {
        with_env("http_proxy", None::<&str>, || {
            with_env("HTTP_PROXY", None::<&str>, || {
                assert_eq!(proxy_for("http://example.com"), None);
            });
        });
    }

    #[test]
    fn test_proxy_for_no_proxy_match_returns_none() {
        with_env("http_proxy", Some("http://proxy"), || {
            with_env("no_proxy", Some(".example.com"), || {
                assert_eq!(proxy_for("http://foo.example.com"), None);
            });
        });
    }

    #[test]
    fn test_proxy_for_empty_proxy_var_returns_none() {
        with_env("http_proxy", Some(""), || {
            assert_eq!(proxy_for("http://example.com"), None);
        });
    }

    #[test]
    fn test_proxy_for_invalid_proxy_value_returns_none() {
        with_env("http_proxy", Some("not a url"), || {
            assert_eq!(proxy_for("http://example.com"), None);
        });
    }

    #[test]
    fn test_proxy_for_adversarial_host_matching() {
        with_env("http_proxy", Some("http://proxy"), || {
            with_env("no_proxy", Some(", .example.com,example.com,"), || {
                assert_eq!(proxy_for("http://example.com"), None);
                assert_eq!(proxy_for("http://foo.example.com"), None);
                with_env("http_proxy", Some("http://proxy"), || {
                    assert!(proxy_for("http://notexample.com").is_some());
                });
            });
        });
    }
}
