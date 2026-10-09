# Burn execution exec-7eb6634de264

- ts: 2026-10-08T20:20:26Z
- lane: nvidia
- task_id: task-06b223e06995
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for proxy_for in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4c08912badb3b43c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26676
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7eb6634de264"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7eb6634de264.txt

## Output excerpt

#[cfg(test)]
mod tests_proxy_for {
    use super::proxy_for;
    use std::env;

    fn with_var<T, F>(key: &str, value: Option<&str>, f: F) -> T
    where
        F: FnOnce() -> T,
    {
        let old = env::var(key).ok();
        if let Some(v) = value {
            env::set_var(key, v);
        } else {
            env::remove_var(key);
        }
        let res = f();
        if let Some(old) = old {
            env::set_var(key, &old);
        } else {
            env::remove_var(key);
        }
        res
    }

    #[test]
    fn test_https_proxy() {
        with_var("https_proxy", Some("http://proxy.test:3128"), || {
            assert!(proxy_for("https://example.com").is_some());
        });
    }

    #[test]
    fn test_http_proxy() {
        with_var("http_proxy", Some("http://proxy.test:3128"), || {
            assert!(proxy_for("http://example.com").is_some());
        });
    }

    #[test]
    fn test_uppercase_fallback() {
        with_var("HTTPS_PROXY", Some("http://proxy.test:3128"), || {
            with_var("https_proxy", None, || {
                assert!(proxy_for("https://example.com").is_some());
            });
        });
    }

    #[test]
    fn test_empty_proxy_env() {
        with_var("http_proxy", Some(""), || {
            assert_eq!(proxy_for("http://example.com"), None);
        });
    }

    #[test]
    fn test_invalid_proxy_value() {
        with_var("http_proxy", Some("not://valid"), || {
            assert_eq!(proxy_for("http://example.com"), None);
        });
    }

    #[test]
    fn test_adversarial_no_proxy_wild
