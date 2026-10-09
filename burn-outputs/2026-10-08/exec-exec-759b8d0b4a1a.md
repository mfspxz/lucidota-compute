# Burn execution exec-759b8d0b4a1a

- ts: 2026-10-08T20:18:57Z
- lane: nvidia
- task_id: task-ea098d58927f
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for strf in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 37c8a936e11d7f57
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14221
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-759b8d0b4a1a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-759b8d0b4a1a.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn strf_returns_some_for_string() {
        let mut m = Map::new();
        m.insert("foo".to_string(), json!("bar"));
        assert_eq!(strf(&m, "foo"), Some("bar".to_string()));
    }

    #[test]
    fn strf_returns_none_for_non_string() {
        let mut m = Map::new();
        m.insert("num".to_string(), json!(42));
        assert_eq!(strf(&m, "num"), None);
    }

    #[test]
    fn strf_returns_none_for_missing_key() {
        let m = Map::new();
        assert_eq!(strf(&m, "missing"), None);
    }

    #[test]
    fn strf_returns_none_for_null() {
        let mut m = Map::new();
        m.insert("null".to_string(), json!(null));
        assert_eq!(strf(&m, "null"), None);
    }

    #[test]
    fn strf_works_with_empty_string_value() {
        let mut m = Map::new();
        m.insert("empty".to_string(), json!(""));
        assert_eq!(strf(&m, "empty"), Some("".to_string()));
    }

    #[test]
    fn strf_adversarial_many_entries() {
        let mut m = Map::new();
        for i in 0..10_000 {
            m.insert(format!("key{}", i), json!(format!("value{}", i)));
        }
        assert_eq!(strf(&m, "key5000"), Some("value5000".to_string()));
        assert_eq!(strf(&m, "nomatch"), None);
    }
}
