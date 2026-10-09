# Burn execution exec-47a73cdb719e

- ts: 2026-10-08T20:38:44Z
- lane: nvidia
- task_id: task-49a4516d5992
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for keys_sorted_no_whitespace in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7e48cb11f5fb9a9f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14201
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-47a73cdb719e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-47a73cdb719e.txt

## Output excerpt

#[cfg(test)]
mod tests_keys_sorted_no_whitespace {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn single_key() {
        let v = json!({"x": 42});
        assert_eq!(canonical(&v).unwrap(), r#"{"x":42}"#);
    }

    #[test]
    fn nested_multiple_levels() {
        let v = json!({"c":{"z":1,"a":2},"b":3,"a":{"y":5,"x":6}});
        assert_eq!(canonical(&v).unwrap(), r#"{"a":{"x":6,"y":5},"b":3,"c":{"a":2,"z":1}}"#);
    }

    #[test]
    fn array_preserves_order() {
        let v = json!({"b":[{"y":2,"a":1},{"z":3}],"a":0});
        assert_eq!(canonical(&v).unwrap(), r#"{"a":0,"b":[{"a":1,"y":2},{"z":3}]}"#);
    }

    #[test]
    fn floats_rejected() {
        assert!(canonical(&json!({"x":1.5})).is_err());
    }

    #[test]
    fn adversarial_large_flat_object() {
        let mut map = Map::new();
        for i in 0..1000 {
            map.insert(format!("key{:04}", i), Value::from(i));
        }
        let v = Value::Object(map);
        assert!(canonical(&v).is_ok());
    }
}
