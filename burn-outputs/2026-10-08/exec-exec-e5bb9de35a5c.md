# Burn execution exec-e5bb9de35a5c

- ts: 2026-10-08T20:24:13Z
- lane: nvidia
- task_id: task-b9f530a50202
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for strf in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 43ceeb62b3ad844f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13078
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e5bb9de35a5c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e5bb9de35a5c.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn returns_string_when_present() {
        let mut m = Map::new();
        m.insert("k".to_string(), json!("hello"));
        assert_eq!(strf(&m, "k"), "hello");
    }

    #[test]
    fn returns_empty_when_key_missing() {
        let m: Map<String, Value> = Map::new();
        assert_eq!(strf(&m, "missing"), "");
    }

    #[test]
    fn returns_empty_when_value_not_string() {
        let mut m = Map::new();
        m.insert("num".to_string(), json!(3.14));
        m.insert("bool".to_string(), json!(true));
        m.insert("arr".to_string(), json!([]));
        assert_eq!(strf(&m, "num"), "");
        assert_eq!(strf(&m, "bool"), "");
        assert_eq!(strf(&m, "arr"), "");
    }

    #[test]
    fn returns_empty_when_value_null() {
        let mut m = Map::new();
        m.insert("n".to_string(), json!(null));
        assert_eq!(strf(&m, "n"), "");
    }

    #[test]
    fn handles_unicode_and_escape_sequences() {
        let mut m = Map::new();
        m.insert("uni".to_string(), json!("café😀\\u0000"));
        let expected = "café😀\x00";
        assert_eq!(strf(&m, "uni"), expected);
    }

    #[test]
    fn resists_panic_on_large_input() {
        let big = "x".repeat(1_000_000);
        let mut m = Map::new();
        m.insert("big".to_string(), json!(big));
        assert_eq!(strf(&m, "big"), big);
    }
}
