# Burn execution exec-b61185d94edb

- ts: 2026-10-08T20:23:32Z
- lane: nvidia
- task_id: task-a3a4dd29f83c
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for proxy_for in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: cefc32e1d71dd07d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19492
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b61185d94edb"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b61185d94edb.txt

## Output excerpt

#[cfg(test)]
mod tests_proxy_for {
    use super::proxy_for;
    use std::env;

    fn with_env<T, F: FnOnce() -> T>(key: &str, value: Option<&str>, f: F) -> T {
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
    fn test_https_proxy_happy() {
        with_env("https_proxy", Some("http://proxy.example.com:3128"), || {
            let url = "https://example.com";
            let proxy = proxy_for(url);
            assert!(proxy.is_some());
            if let Some(p) = proxy {
                assert_eq!(p.as_str(), "http://proxy.example.com:3128");
            }
        });
    }

    #[test]
    fn test_http_proxy_happy() {
        with_env("http_proxy", Some("http://proxy.internal:8080"), || {
            let url = "http://internal.local";
            let proxy = proxy_for(url);
            assert!(proxy.is_some());
            if let Some(p) = proxy {
                assert_eq!(p.as_str(), "http://proxy.internal:8080");
            }
        });
    }

    #[test]
    fn test_no_proxy_match_returns_none() {
        with_env("http_proxy", Some("http://proxy:8080"), || {
            with_env("no_proxy", Some(".example.com, test.local"), || {
                assert_eq!(proxy_for("http://sub.example.com"), None);
                assert_eq!(proxy_for("http://example.com"), None);
                assert_eq!(proxy_for("http://test.local"), None);
                assert!(proxy_for("http://other.com").is_some());
            });
        });
    }

    #[test]
    fn test_empty_proxy_env_var_returns_none() {
        with_env("http_proxy", Some(""), || {
            assert_eq!(proxy_for("http://example.com"), None);
        });
    }

    #[test]
    fn test_invalid_proxy_string_returns_none() {
        with_env("http_proxy", Some("not a valid proxy"), || {
            assert_eq!(proxy_for("http://example.com"), None);
        });
    }

    #[test]
    fn test_adversarial_no_proxy_formatting() {
        with_env("http_proxy", Some("http://proxy:8080"), || {
            with_env(
                "no_proxy",
                Some("  , .example.com ,  ,EXAMPLE.COM,,  "),
                || {
                    assert_eq!(proxy_for("http://Example.com"), None);
                    assert_eq!(proxy_for("http://foo.Example.com"), None);
                    assert!(proxy_for("http://example.org").is_some());
                },
            );
        });
    }
}
