# Burn execution exec-0aa6e44a7f53

- ts: 2026-10-08T20:39:32Z
- lane: nvidia
- task_id: task-adb2062a5675
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for proxy_for in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b95c8c5998defc91
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 10903
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0aa6e44a7f53"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0aa6e44a7f53.txt

## Output excerpt

#[cfg(test)]
mod tests_proxy_for {
    use super::proxy_for;
    use std::env;
    use ureq::Proxy;

    fn with_env<F>(key: &str, val: Option<&str>, f: F)
    where
        F: FnOnce(),
    {
        match val {
            Some(v) => env::set_var(key, v),
            None => env::remove_var(key),
        }
        f();
        match val {
            Some(_) => env::remove_var(key),
            None => {}
        }
    }

    #[test]
    fn test_https_proxy_happy() {
        with_env("https_proxy", Some("http://proxy.example:8080"), || {
            let res = proxy_for("https://example.com");
            assert!(res.is_some());
            if let Some(p) = res {
                assert_eq!(p.uri().as_str(), "http://proxy.example:8080");
            }
        });
    }

    #[test]
    fn test_http_proxy_happy() {
        with_env("http_proxy", Some("http://proxy.example:8080"), || {
            let res = proxy_for("http://example.com");
            assert!(res.is_some());
            if let Some(p) = res {
                assert_eq!(p.uri().as_str(), "http://proxy.example:8080");
            }
        });
    }

    #[test]
    fn test_no_proxy_match_returns_none() {
        with_env("http_proxy", Some("http://proxy.example:8080"), || {
            with_env("no_proxy", Some(".example.com"), || {
                let res = proxy_for("http://sub.example.com");
                assert_eq!(res, None);
            });
        });
    }

    #[test]
    fn test_empty_proxy_var_returns_none() {
        with_env("http_proxy", Some(""), || {
            let res = proxy_for("http://example.com");
            assert_eq!(res, None);
        });
    }

    #[test]
    fn test_missing_proxy_env_returns_none() {
        with_env("http_proxy", None::<&str>, || {
            let res = proxy_for("http://example.com");
            assert_eq!(res, None);
        });
    }

    #[test]
    fn test_adversarial_proxy_value_does_not_panic() {
        with_env("http_proxy", Some("not a url!!"), || {
            let res = proxy_for("http://example.com");
            assert_eq!(res, None);
        });
    }
}
