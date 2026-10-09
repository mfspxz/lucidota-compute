# Burn execution exec-5ee544beca24

- ts: 2026-10-08T21:08:55Z
- lane: nvidia
- task_id: task-fffddcf0b53a
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for proxy_for in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6e94241349bcb651
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 9842
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5ee544beca24"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5ee544beca24.txt

## Output excerpt

#[cfg(test)]
mod tests_proxy_for {
    use super::*;
    use std::env;

    #[test]
    fn https_proxy_happy_path() {
        env::set_var("https_proxy", "http://proxy.example:3128");
        let res = proxy_for("https://internal.service/health");
        env::remove_var("https_proxy");
        assert!(res.is_some());
        if let Some(p) = res {
            assert_eq!(p.uri().as_str(), "http://proxy.example:3128");
        }
    }

    #[test]
    fn http_proxy_happy_path() {
        env::set_var("http_proxy", "http://corp.proxy:8080");
        let res = proxy_for("http://intranet.local/status");
        env::remove_var("http_proxy");
        assert!(res.is_some());
        if let Some(p) = res {
            assert_eq!(p.uri().as_str(), "http://corp.proxy:8080");
        }
    }

    #[test]
    fn no_proxy_exact_match_returns_none() {
        env::set_var("http_proxy", "http://proxy:8080");
        env::set_var("no_proxy", "internal.host");
        let res = proxy_for("http://internal.host/metrics");
        env::remove_var("http_proxy");
        env::remove_var("no_proxy");
        assert_eq!(res, None);
    }

    #[test]
    fn invalid_proxy_value_returns_none() {
        env::set_var("https_proxy", "not a valid uri");
        let res = proxy_for("https://example.com");
        env::remove_var("https_proxy");
        assert_eq!(res, None);
    }

    #[test]
    fn empty_proxy_var_is_ignored() {
        env::set_var("http_proxy", "");
        env::set_var("HTTP_PROXY", "   ");
        let res = proxy_for("http://example.com");
        env::remove_var("http_proxy");
        env::remove_var("HTTP_PROXY");
        assert_eq!(res, None);
    }

    #[test]
    fn adversarial_no_proxy_with_dot_and_empty_entries() {
        env::set_var("http_proxy", "http://proxy:3128");
        env::set_var("no_proxy", ",.internal.,,example.com,");
        // host "api.internal.example" should match ".internal." pattern -> no proxy
        let res1 = proxy_for("http://api.internal.example/path");
        // host "example.com" matches exact pattern -> no proxy
        let res2 = proxy_for("http://example.com/");
        // host "other.com" does not match -> proxy should be returned
        env::set_var("http_proxy", "http://proxy:3128");
        let res3 = proxy_for("http://other.com/");
        env::remove_var("http_proxy");
        env::remove_var("no_proxy");
        assert_eq!(res1, None);
        assert_eq!(res2, None);
        assert!(res3.is_some());
    }
}
