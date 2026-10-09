# Burn execution exec-bb654bc80b48

- ts: 2026-10-08T20:13:24Z
- lane: nvidia
- task_id: task-5c4dc9aabf65
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for strf in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 918fd77b5fb58b45
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16259
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-bb654bc80b48"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-bb654bc80b48.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{json, Value, Map};

    #[test]
    fn strf_returns_string_when_present() {
        let mut m = Map::new();
        m.insert("foo".to_string(), json!("bar"));
        assert_eq!(strf(&m, "foo"), "bar");
    }

    #[test]
    fn strf_returns_empty_string_when_value_is_empty() {
        let mut m = Map::new();
        m.insert("empty".to_string(), json!(""));
        assert_eq!(strf(&m, "empty"), "");
    }

    #[test]
    fn strf_preserves_whitespace_string() {
        let mut m = Map::new();
        m.insert("ws".to_string(), json!("  \t\n"));
        assert_eq!(strf(&m, "ws"), "  \t\n");
    }

    #[test]
    fn strf_returns_empty_on_null_value() {
        let mut m = Map::new();
        m.insert("null".to_string(), json!(null));
        assert_eq!(strf(&m, "null"), "");
    }

    #[test]
    fn strf_returns_empty_on_non_scalar_value() {
        let mut m = Map::new();
        m.insert("arr".to_string(), json!(vec![1, 2, 3]));
        assert_eq!(strf(&m, "arr"), "");

        let mut m2 = Map::new();
        m2.insert("obj".to_string(), json!({ "a": 1 }));
        assert_eq!(strf(&m2, "obj"), "");
    }

    #[test]
    fn strf_handles_very_large_string_without_panic() {
        let big = "x".repeat(1_000_000);
        let mut m = Map::new();
        m.insert("big".to_string(), json!(big.clone()));
        assert_eq!(strf(&m, "big"), big);
    }
}
