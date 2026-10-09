# Burn execution exec-4ab047833a6e

- ts: 2026-10-08T20:25:52Z
- lane: nvidia
- task_id: task-5e42c8428913
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for hash_record in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 81d3bb3165d6bf7d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18592
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4ab047833a6e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4ab047833a6e.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn hash_returns_hex_string_of_expected_length() {
        let v = json!({"foo": "bar"});
        let hash = hash_record(&v).expect("hashing succeeded");
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn hash_is_deterministic_across_key_order() {
        let v1 = json!({"z": 1, "a": {"y": 2, "b": 3}});
        let v2 = json!({"a": {"b": 3, "y": 2}, "z": 1});
        assert_eq!(
            hash_record(&v1).expect("v1 hash"),
            hash_record(&v2).expect("v2 hash")
        );
    }

    #[test]
    fn hash_works_for_nested_arrays_and_objects() {
        let v = json!({
            "list": [1, {"x": 2}, null],
            "obj": {"inner": true, "num": 42}
        });
        let h1 = hash_record(&v).expect("hash nested");
        let h2 = hash_record(&v).expect("hash nested again");
        assert_eq!(h1, h2);
    }

    #[test]
    fn hash_errors_on_float_numbers() {
        let v = json!({"pi": 3.14});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_errors_on_non_integer_number() {
        let v = json!({"score": 2.0});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_resists_deeply_nested_hostile_input() {
        let mut depth = 0;
        let mut cur: Value = json!({});
        while depth < 1000 {
            let mut map = Map::new();
            map.insert("a".to_string(), cur);
            cur = Value::Object(map);
            depth += 1;
        }
        let hash = hash_record(&cur).expect("deep nesting should hash");
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }
}
