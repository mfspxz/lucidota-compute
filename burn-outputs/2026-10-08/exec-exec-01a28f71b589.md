# Burn execution exec-01a28f71b589

- ts: 2026-10-08T20:28:16Z
- lane: nvidia
- task_id: task-bea03b1b5e5b
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for strf in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 63f6851125cafbb1
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 70870
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-01a28f71b589"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-01a28f71b589.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::strf;
    use serde_json::{Map, Value};

    #[test]
    fn returns_value_when_present() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::String("hello".to_string()));
        assert_eq!(strf(&m, "key"), "hello");
    }

    #[test]
    fn returns_empty_when_key_missing() {
        let m = Map::new();
        assert_eq!(strf(&m, "missing"), "");
    }

    #[test]
    fn returns_empty_when_value_not_string() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "num"), "");
        m.insert("obj".to_string(), Value::Object(Map::new()));
        assert_eq!(strf(&m, "obj"), "");
        m.insert("bool".to_string(), Value::Bool(true));
        assert_eq!(strf(&m, "bool"), "");
        m.insert("null".to_string(), Value::Null);
        assert_eq!(strf(&m, "null"), "");
    }

    #[test]
    fn boundary_empty_map_and_key() {
        let m = Map::new();
        assert_eq!(strf(&m, ""), "");
    }

    #[test]
    fn adversarial_unicode_and_control_chars() {
        let mut m = Map::new();
        let key = "😀\u{200D}🚀";
        m.insert(key.clone(), Value::String("✅".to_string()));
        assert_eq!(strf(&m, &key), "✅");
        m.insert("nullchar".to_string(), Value::String("a\0b".to_string()));
        assert_eq!(strf(&m, "nullchar"), "a\0b");
        let long_key = "x".repeat(10_000);
        m.insert(long_key.clone(), Value::String("long".to_string()));
        assert_eq!(strf(&m, &long_key), "long");
    }

    #[test]
    fn adversarial_hostile_caller_returns_string() {
        let mut m = Map::new();
        for i in 0..1000usize {
            m.insert(format!("k{i}"), Value::String(format!("v{i}")));
        }
        assert_eq!(strf(&m, "nonexistent"), "");
        for i in 0..10 {
            assert_eq!(strf(&m, &format!("k{i}")), format!("v{i}"));
        }
    }
}
