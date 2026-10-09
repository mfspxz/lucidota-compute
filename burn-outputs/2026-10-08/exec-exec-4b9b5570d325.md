# Burn execution exec-4b9b5570d325

- ts: 2026-10-08T20:53:20Z
- lane: nvidia
- task_id: task-4ee4632aed26
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for strf in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3fe50a39f315813b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15090
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4b9b5570d325"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4b9b5570d325.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn happy_path_string() {
        let mut m = Map::new();
        m.insert("foo".to_string(), json!("bar"));
        assert_eq!(strf(&m, "foo"), "bar");
    }

    #[test]
    fn happy_path_empty_string() {
        let mut m = Map::new();
        m.insert("foo".to_string(), json!(""));
        assert_eq!(strf(&m, "foo"), "");
    }

    #[test]
    fn boundary_missing_key() {
        let m: Map<String, Value> = Map::new();
        assert_eq!(strf(&m, "any"), "");
    }

    #[test]
    fn boundary_non_string_value() {
        let mut m = Map::new();
        m.insert("num".to_string(), json!(42));
        assert_eq!(strf(&m, "num"), "");
        m.insert("bool".to_string(), json!(true));
        assert_eq!(strf(&m, "bool"), "");
        m.insert("null".to_string(), json!(null));
        assert_eq!(strf(&m, "null"), "");
        m.insert("obj".to_string(), json!({}));
        assert_eq!(strf(&m, "obj"), "");
        m.insert("arr".to_string(), json!([]));
        assert_eq!(strf(&m, "arr"), "");
    }

    #[test]
    fn error_path_key_present_but_wrong_type() {
        let mut m = Map::new();
        m.insert("bad".to_string(), json!(["array"]));
        assert_eq!(strf(&m, "bad"), "");
    }

    #[test]
    fn adversarial_hostile_input() {
        let long_key = "x".repeat(10_000);
        let weird_val = "😀\0🚀☃";
        let mut m = Map::new();
        m.insert(long_key.clone(), json!(weird_val));
        assert_eq!(strf(&m, &long_key), weird_val);
        assert_eq!(strf(&m, "nonexistent"), "");
    }
}
