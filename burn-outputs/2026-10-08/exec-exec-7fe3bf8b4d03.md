# Burn execution exec-7fe3bf8b4d03

- ts: 2026-10-08T20:24:13Z
- lane: nvidia
- task_id: task-374cfce8007c
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for strf in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9cddc7e05afdb6b0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20817
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7fe3bf8b4d03"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7fe3bf8b4d03.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_strf {
    use super::strf;
    use serde_json::{Map, Value};

    #[test]
    fn strf_happy_path_string() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::String("value".to_string()));
        assert_eq!(strf(&m, "key"), "value");
    }

    #[test]
    fn strf_boundary_missing_key() {
        let m = Map::new();
        assert_eq!(strf(&m, "missing"), "");
    }

    #[test]
    fn strf_boundary_non_string_value() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        m.insert("bool".to_string(), Value::Bool(true));
        m.insert("null".to_string(), Value::Null);
        m.insert("obj".to_string(), Value::Object(Map::new()));
        m.insert("arr".to_string(), Value::Array(vec![]));
        assert_eq!(strf(&m, "num"), "");
        assert_eq!(strf(&m, "bool"), "");
        assert_eq!(strf(&m, "null"), "");
        assert_eq!(strf(&m, "obj"), "");
        assert_eq!(strf(&m, "arr"), "");
    }

    #[test]
    fn strf_error_path_empty_key() {
        let mut m = Map::new();
        m.insert("".to_string(), Value::String("empty_key".to_string()));
        assert_eq!(strf(&m, ""), "empty_key");
    }

    #[test]
    fn strf_error_path_very_long_key() {
        let long_key = "x".repeat(10_000);
        let mut m = Map::new();
        m.insert(long_key.clone(), Value::String("found".to_string()));
        assert_eq!(strf(&m, &long_key), "found");
    }

    #[test]
    fn strf_adversarial_hostile_input() {
        let mut m = Map::new();
        m.insert("weird".to_string(), Value::String("\0".repeat(5)));
        let expected = "\0".repeat(5);
        assert_eq!(strf(&m, "weird"), expected);

        let mut big = Map::new();
        for i in 0..1000 {
            big.insert(format!("k{i}"), Value::String(format!("v{i}")));
        }
        assert_eq!(strf(&big, "k500"), "v500");
    }
}
```
