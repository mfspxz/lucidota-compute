# Burn execution exec-e1cb2ca61a8b

- ts: 2026-10-08T20:47:09Z
- lane: nvidia
- task_id: task-3512f9b360eb
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for strf in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e3e7bcbd7455855b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 40655
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e1cb2ca61a8b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e1cb2ca61a8b.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::strf;
    use serde_json::{Map, Value};

    fn map_from<K, V>(pairs: K) -> Map<String, Value>
    where
        K: IntoIterator<Item = (String, V)>,
        V: Into<Value>,
    {
        let mut m = Map::new();
        for (k, v) in pairs {
            m.insert(k, v.into());
        }
        m
    }

    #[test]
    fn happy_path_key_present() {
        let m = map_from([("foo".to_string(), "bar")]);
        assert_eq!(strf(&m, "foo"), "bar");
    }

    #[test]
    fn happy_path_key_missing_returns_empty() {
        let m = map_from([("a".to_string(), 1)]);
        assert_eq!(strf(&m, "b"), "");
    }

    #[test]
    fn happy_path_non_string_value_returns_empty() {
        let m = map_from([("num".to_string(), 42), ("null".to_string(), Value::Null)]);
        assert_eq!(strf(&m, "num"), "");
        assert_eq!(strf(&m, "null"), "");
    }

    #[test]
    fn error_path_very_long_key() {
        let long_key = "x".repeat(10_000);
        let m = map_from([(long_key.clone(), "value")]);
        assert_eq!(strf(&m, &long_key), "value");
    }

    #[test]
    fn error_path_key_with_nul_bytes() {
        let key = "key\0withnul";
        let m = map_from([(key.to_string(), "ok")]);
        assert_eq!(strf(&m, key), "ok");
    }

    #[test]
    fn adversarial_hostile_caller_deep_nested_value() {
        let mut v = Value::String("inner".to_string());
        for _ in 0..1000 {
            v = Value::Object(map_from([("x".to_string(), v)]));
        }
        let m = map_from([("deep".to_string(), v)]);
        assert_eq!(strf(&m, "deep"), "");
    }
}
