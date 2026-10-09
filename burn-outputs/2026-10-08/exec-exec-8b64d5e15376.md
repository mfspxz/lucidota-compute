# Burn execution exec-8b64d5e15376

- ts: 2026-10-08T20:42:50Z
- lane: nvidia
- task_id: task-04b61ae8b431
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for proxy_for in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: bad28f4282afb1f5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13900
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8b64d5e15376"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8b64d5e15376.txt

## Output excerpt

#[cfg(test)]
mod tests_proxy_for {
    use super::proxy_for;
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
    fn test_https_proxy_happy() {
        with_env("https_proxy", Some("http://proxy.example.com:8080"), || {
            let res = proxy_for("https://example.com");
            assert_eq!(res.map(|p| p.uri().to_string()), Some("http://proxy.example.com:8080".to_string()));
        })
    }

    #[test]
    fn test_http_proxy_happy() {
        with_env("http_proxy", Some("http://proxy.example.com:8080"), || {
            let res = proxy_for("http://example.com");
            assert_eq!(res.map(|p| p.uri().to_string()), Some("http://proxy.example.com:8080".to_string()));
        })
    }

    #[test]
    fn test_no_proxy_match_returns_none() {
        with_env("http_proxy", Some("http://proxy.example.com:8080"), || {
            with_env("no_proxy", Some(".example.com"), || {
                let res = proxy_for("http://sub.example.com");
                assert_eq!(res, None);
            })
        })
    }

    #[test]
    fn test_empty_proxy_env_returns_none() {
        with_env("http_proxy", Some(""), || {
            let res = proxy_for("http://example.com");
            assert_eq!(res, None);
        })
    }

    #[test]
    fn test_invalid_proxy_string_returns_none() {
        with_env("http_proxy", Some("not a valid url"), || {
            let res = proxy_for("http://example.com");
            assert_eq!(res, None);
        })
    }

    #[test]
    fn test_adversarial_malformed_input() {
        with_env("http_proxy", Some("http://proxy.example.com:8080"), || {
            // leading spaces, still http
            let res = proxy_for("  http://example.com");
            assert_eq!(res.map(|p| p.uri().to_string()), Some("http://proxy.example.com:8080".to_string()));
            // uppercase HTTPS not recognized as https
            let res2 = proxy_for("HTTPS://example.com");
            assert_eq!(res2.map(|p| p.uri().to_string()), Some("http://proxy.example.com:8080".to_string()));
            // extremely long host
            let long = "a".repeat(10_000);
            let url = format!("http://{}.example.com", long);
            let res3 = proxy_for(&url);
            assert_eq!(res3.map(|p| p.uri().to_string()), Some("http://proxy.example.com:8080".to_string()));
        })
    }
}
