# Burn execution exec-436fda4030be

- ts: 2026-10-08T20:29:03Z
- lane: nvidia
- task_id: task-55f03b7de69c
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for hash_record in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b934cdc2be7b5ceb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16964
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-436fda4030be"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-436fda4030be.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn hash_empty_object() {
        let v = json!({});
        let h = hash_record(&v).unwrap();
        assert_eq!(h.len(), 64);
        assert_eq!(h, hash_record(&v).unwrap());
    }

    #[test]
    fn hash_nested_object() {
        let v = json!({"a":{"b":1},"c":null});
        let h1 = hash_record(&v).unwrap();
        let h2 = hash_record(&v).unwrap();
        assert_eq!(h1, h2);
    }

    #[test]
    fn hash_array_of_primitives() {
        let v = json!([1,2,3]);
        let h = hash_record(&v).unwrap();
        assert_eq!(h.len(), 64);
        assert_eq!(h, hash_record(&v).unwrap());
    }

    #[test]
    fn hash_error_on_float() {
        let v = json!({"x":1.5});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_error_on_nested_float() {
        let v = json!({"a":{"b":1.5}});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting() {
        let mut v = Value::Object(Map::new());
        let mut cur = &mut v;
        for _ in 0..1000 {
            let next = Value::Object(Map::new());
            if let Value::Object(map) = cur {
                map.insert("k".to_string(), next);
                if let Some(val) = map.get_mut("k") {
                    cur = val;
                } else {
                    break;
                }
            } else {
                break;
            }
        }
        assert!(hash_record(&v).is_ok());
    }
}
