# Burn execution exec-def5442ea95d

- ts: 2026-10-08T21:09:48Z
- lane: nvidia
- task_id: task-4c885847f8a5
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for strf in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 29c555564360af2d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17696
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-def5442ea95d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-def5442ea95d.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{Value, Map, json};

    #[test]
    fn strf_returns_string_when_key_present() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("foo".to_string(), json!("bar"));
        assert_eq!(strf(&m, "foo"), "bar");
    }

    #[test]
    fn strf_returns_empty_string_when_value_is_empty() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("foo".to_string(), json!(""));
        assert_eq!(strf(&m, "foo"), "");
    }

    #[test]
    fn strf_handles_long_string_boundary() {
        let long = "x".repeat(10_000);
        let mut m: Map<String, Value> = Map::new();
        m.insert("big".to_string(), json!(long));
        assert_eq!(strf(&m, "big"), long);
    }

    #[test]
    fn strf_returns_empty_when_key_missing() {
        let m: Map<String, Value> = Map::new();
        assert_eq!(strf(&m, "missing"), "");
    }

    #[test]
    fn strf_returns_empty_when_value_is_not_string() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("num".to_string(), json!(42));
        m.insert("bool".to_string(), json!(true));
        m.insert("obj".to_string(), json!({}));
        m.insert("arr".to_string(), json!([]));
        assert_eq!(strf(&m, "num"), "");
        assert_eq!(strf(&m, "bool"), "");
        assert_eq!(strf(&m, "obj"), "");
        assert_eq!(strf(&m, "arr"), "");
    }

    #[test]
    fn strf_adversarial_hostile_input() {
        let hostile = "😀🚀\n\t\r\\\"";
        let mut m: Map<String, Value> = Map::new();
        m.insert("host".to_string(), json!(hostile));
        assert_eq!(strf(&m, "host"), hostile);
    }
}
