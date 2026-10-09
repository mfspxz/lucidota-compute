# Burn execution exec-31999a933ffc

- ts: 2026-10-08T20:49:25Z
- lane: nvidia
- task_id: task-e1f27f322935
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for proxy_for in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 45b69c170489260b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21632
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-31999a933ffc"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-31999a933ffc.txt

## Output excerpt

#[cfg(test)]
mod tests_proxy_for {
    use super::*;
    use std::env;

    #[test]
    fn test_https_proxy_returns_some_when_set() {
        env::set_var("https_proxy", "http://proxy.example:8080");
        let res = proxy_for("https://example.com/");
        env::remove_var("https_proxy");
        assert!(res.is_some());
        if let Some(p) = res {
            assert_eq!(p.uri(), "http://proxy.example:8080");
        }
    }

    #[test]
    fn test_http_proxy_returns_some_when_set() {
        env::set_var("http_proxy", "http://proxy.local:3128");
        let res = proxy_for("http://internal.site/");
        env::remove_var("http_proxy");
        assert!(res.is_some());
        if let Some(p) = res {
            assert_eq!(p.uri(), "http://proxy.local:3128");
        }
    }

    #[test]
    fn test_no_proxy_subdomain_match_returns_none() {
        env::set_var("http_proxy", "http://proxy");
        env::set_var("no_proxy", ".example.com");
        let res = proxy_for("http://api.example.com/service");
        env::remove_var("http_proxy");
        env::remove_var("no_proxy");
        assert_eq!(res, None);
    }

    #[test]
    fn test_no_proxy_exact_match_returns_none() {
        env::set_var("http_proxy", "http://proxy");
        env::set_var("no_proxy", "example.com");
        let res = proxy_for("http://example.com/");
        env::remove_var("http_proxy");
        env::remove_var("no_proxy");
        assert_eq!(res, None);
    }

    #[test]
    fn test_invalid_proxy_value_returns_none() {
        env::set_var("http_proxy", "not-a-valid-proxy");
        let res = proxy_for("http://example.com");
        env::remove_var("http_proxy");
        assert_eq!(res, None);
    }

    #[test]
    fn test_adversarial_empty_no_proxy_patterns_does_not_block_proxy() {
        env::set_var("http_proxy", "http://proxy");
        env::set_var("no_proxy", ",,,,");
        let res = proxy_for("http://example.com/");
        env::remove_var("http_proxy");
        env::remove_var("no_proxy");
        assert!(res.is_some());
    }
}
