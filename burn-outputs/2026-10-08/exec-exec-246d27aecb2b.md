# Burn execution exec-246d27aecb2b

- ts: 2026-10-08T21:18:43Z
- lane: nvidia
- task_id: task-0390010d2d17
- kind: testgen_rs (round 18)
- objective: generate 6 unit tests for proxy_for in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 27fc76306a90bb1e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 10362
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-246d27aecb2b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-246d27aecb2b.txt

## Output excerpt

#[cfg(test)]
mod tests_proxy_for {
    use super::proxy_for;
    use std::env;

    fn with_var<T, F>(key: &str, val: Option<&str>, f: F) -> T
    where
        F: FnOnce() -> T,
    {
        let prev = env::var(key).ok();
        match val {
            Some(v) => env::set_var(key, v),
            None => env::remove_var(key),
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
    fn http_proxy_happy() {
        with_var("http_proxy", Some("http://proxy.example:3128"), || {
            let res = proxy_for("http://example.com");
            assert!(res.is_some());
        });
    }

    #[test]
    fn https_proxy_happy() {
        with_var("https_proxy", Some("https://proxy.example:3129"), || {
            let res = proxy_for("https://example.com");
            assert!(res.is_some());
        });
    }

    #[test]
    fn no_proxy_matches_returns_none() {
        with_var("http_proxy", Some("http://proxy.example:3128"), || {
            with_var("no_proxy", Some(".example.com"), || {
                let res = proxy_for("http://sub.example.com");
                assert_eq!(res, None);
            });
        });
    }

    #[test]
    fn invalid_proxy_value_returns_none() {
        with_var("http_proxy", Some("not a valid proxy"), || {
            let res = proxy_for("http://example.com");
            assert_eq!(res, None);
        });
    }

    #[test]
    fn empty_proxy_env_is_ignored() {
        with_var("http_proxy", Some(""), || {
            let res = proxy_for("http://example.com");
            assert_eq!(res, None);
        });
    }

    #[test]
    fn adversarial_no_proxy_with_dot_and_spaces() {
        with_var("http_proxy", Some("http://proxy.example:3128"), || {
            with_var("no_proxy", Some("  .example.com,  ,bad.. "), || {
                // Should not panic and should treat patterns correctly
                let res = proxy_for("http://example.com");
                // .example.com matches, so expect None
                assert_eq!(res, None);
            });
        });
    }
}
