# Burn execution exec-04c9b2c9db9b

- ts: 2026-10-08T20:30:02Z
- lane: nvidia
- task_id: task-0eabe28c09d0
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for proxy_for in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7be0ecd46f6a1c03
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21822
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-04c9b2c9db9b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-04c9b2c9db9b.txt

## Output excerpt

#[cfg(test)]
mod tests_proxy_for {
    use super::proxy_for;
    use std::env;
    use ureq::Proxy;

    #[test]
    fn test_https_proxy_happy() {
        env::set_var("https_proxy", "http://proxy.example.com:8080");
        let res = proxy_for("https://example.com/path");
        env::remove_var("https_proxy");
        assert_eq!(
            res.map(|p| p.uri().to_string()),
            Some("http://proxy.example.com:8080".to_string())
        );
    }

    #[test]
    fn test_http_proxy_happy() {
        env::set_var("http_proxy", "http://proxy.example.com:8080");
        let res = proxy_for("http://example.com/path");
        env::remove_var("http_proxy");
        assert_eq!(
            res.map(|p| p.uri().to_string()),
            Some("http://proxy.example.com:8080".to_string())
        );
    }

    #[test]
    fn test_no_proxy_exact_match() {
        env::set_var("http_proxy", "http://proxy.example.com:8080");
        env::set_var("no_proxy", "example.com");
        let res = proxy_for("http://example.com/");
        env::remove_var("http_proxy");
        env::remove_var("no_proxy");
        assert_eq!(res, None);
    }

    #[test]
    fn test_no_proxy_subdomain_match() {
        env::set_var("http_proxy", "http://proxy.example.com:8080");
        env::set_var("no_proxy", ".example.com");
        let res = proxy_for("http://api.example.com/");
        env::remove_var("http_proxy");
        env::remove_var("no_proxy");
        assert_eq!(res, None);
    }

    #[test]
    fn test_invalid_proxy_value() {
        env::set_var("http_proxy", "invalid proxy string with spaces");
        let res = proxy_for("http://example.com/");
        env::remove_var("http_proxy");
        assert_eq!(res, None);
    }

    #[test]
    fn test_missing_host_skip_no_proxy() {
        env::set_var("http_proxy", "http://proxy.example.com:8080");
        env::set_var("no_proxy", "example.com");
        let res = proxy_for("http:///path");
        env::remove_var("http_proxy");
        env::remove_var("no_proxy");
        assert_eq!(
            res.map(|p| p.uri().to_string()),
            Some("http://proxy.example.com:8080".to_string())
        );
    }

    #[test]
    fn test_adversarial_env_and_url() {
        env::set_var("http_proxy", "");
        env::set_var("HTTPS_PROXY", "http://goodproxy:3128");
        env::set_var("no_proxy", ",,,.evil,,");
        let res = proxy_for("https://sub.evil.com/");
        env::remove_var("http_proxy");
        env::remove_var("HTTPS_PROXY");
        env::remove_var("no_proxy");
        assert_eq!(
            res.map(|p| p.uri().to_string()),
            Some("http://goodproxy:3128".to_string())
        );
    }
}
