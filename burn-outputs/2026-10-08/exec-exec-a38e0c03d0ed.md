# Burn execution exec-a38e0c03d0ed

- ts: 2026-10-08T20:46:15Z
- lane: nvidia
- task_id: task-0eb769938a7c
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for proxy_for in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f993c461721f3d69
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25434
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a38e0c03d0ed"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a38e0c03d0ed.txt

## Output excerpt

```rust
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
        let result = f();
        if let Some(v) = prev {
            env::set_var(key, v);
        } else {
            env::remove_var(key);
        }
        result
    }

    #[test]
    fn http_proxy_happy_path() {
        with_env("http_proxy", Some("http://proxy.example:3128"), || {
            let res = proxy_for("http://example.com");
            assert!(res.is_some());
            if let Some(p) = res {
                assert_eq!(p.uri().as_str(), "http://proxy.example:3128");
            }
        });
    }

    #[test]
    fn https_proxy_happy_path() {
        with_env("https_proxy", Some("https://proxy.example:3129"), || {
            let res = proxy_for("https://example.com");
            assert!(res.is_some());
            if let Some(p) = res {
                assert_eq!(p.uri().as_str(), "https://proxy.example:3129");
            }
        });
    }

    #[test]
    fn no_proxy_boundary_match() {
        with_env("http_proxy", Some("http://proxy.example:3128"), || {
            with_env("no_proxy", Some(".example.com"), || {
                let res = proxy_for("http://sub.example.com");
                assert_eq!(res, None);
            });
        });
    }

    #[test]
    fn error_invalid_proxy_string() {
        with_env("http_proxy", Some("not a proxy"), || {
            let res = proxy_for("http://example.com");
            assert_eq!(res, None);
        });
    }

    #[test]
    fn error_missing_proxy_env() {
        with_env("http_proxy", None::<&str>, || {
            with_env("https_proxy", None::<&str>, || {
                let res = proxy_for("http://example.com");
                assert_eq!(res, None);
            });
        });
    }

    #[test]
    fn adversarial_no_proxy_weird_patterns() {
        with_env("http_proxy", Some("http://proxy.example:3128"), || {
            with_env("no_proxy", Some(",,.,example,,com,"), || {
                // After split and trim, only "example" remains; host "sub.example.com" ends with ".example"
                let res = proxy_for("http://sub.example.com");
                assert_eq!(res, None);
            });
        });
    }
}
```
