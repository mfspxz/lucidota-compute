# Burn execution exec-31b2f540a2fd

- ts: 2026-10-08T20:26:50Z
- lane: nvidia
- task_id: task-8a7529dcb1d8
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for proxy_for in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2a653bd9592ae726
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23595
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-31b2f540a2fd"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-31b2f540a2fd.txt

## Output excerpt

#[cfg(test)]
mod tests_proxy_for {
    use super::*;
    use std::env;
    use ureq::Proxy;

    #[test]
    fn test_proxy_for_https_happy() {
        env::set_var("https_proxy", "http://proxy.example:3128");
        let res = proxy_for("https://foo.com");
        env::remove_var("https_proxy");
        assert!(res.is_some());
        if let Some(p) = res {
            assert_eq!(p.uri(), "http://proxy.example:3128");
        }
    }

    #[test]
    fn test_proxy_for_http_uppercase_fallback() {
        env::set_var("HTTP_PROXY", "http://upper.proxy:8080");
        let res = proxy_for("http://foo.com");
        env::remove_var("HTTP_PROXY");
        assert!(res.is_some());
        if let Some(p) = res {
            assert_eq!(p.uri(), "http://upper.proxy:8080");
        }
    }

    #[test]
    fn test_proxy_for_no_proxy_exclusion() {
        env::set_var("http_proxy", "http://proxy:8080");
        env::set_var("no_proxy", "example.com");
        let res = proxy_for("http://example.com/path");
        env::remove_var("http_proxy");
        env::remove_var("no_proxy");
        assert_eq!(res, None);
    }

    #[test]
    fn test_proxy_for_empty_env_var() {
        env::set_var("http_proxy", "");
        let res = proxy_for("http://foo.com");
        env::remove_var("http_proxy");
        assert_eq!(res, None);
    }

    #[test]
    fn test_proxy_for_invalid_proxy_string() {
        env::set_var("http_proxy", "not a valid proxy");
        let res = proxy_for("http://foo.com");
        env::remove_var("http_proxy");
        assert_eq!(res, None);
    }

    #[test]
    fn test_proxy_for_adversarial_no_proxy_and_unicode() {
        // Hostile caller sets weird values; ensure no panic.
        env::set_var("http_proxy", "http://proxy:3128");
        env::set_var(
            "no_proxy",
            "  ,, .example.com ,  ,,,   ☃🚀 ,",
        ); // includes spaces, commas, dots, empty items, unicode
        let res = proxy_for("http://sub.example.com");
        env::remove_var("http_proxy");
        env::remove_var("no_proxy");
        // host matches pattern after trimming dots -> should be excluded
        assert_eq!(res, None);
    }
}
