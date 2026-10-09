# Burn execution exec-c8fcadf71238

- ts: 2026-10-08T20:30:19Z
- lane: nvidia
- task_id: task-7877358994ed
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for canonical_value in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4d87a8966c7a83f4
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16001
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c8fcadf71238"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c8fcadf71238.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::json;

    #[test]
    fn canonical_value_integer_unchanged() {
        let v = json!(42);
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn canonical_value_boolean_unchanged() {
        let v = json!(true);
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn canonical_value_empty_object() {
        let v = json!({});
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn canonical_value_float_err() {
        let v = json!(3.14);
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn canonical_value_nested_float_err() {
        let v = json!({"a": 1.5});
        assert!(canonical_value(&v).is_err());
    }

    fn deep_object(depth: usize) -> Value {
        if depth == 0 {
            json!({})
        } else {
            json!({ "k": deep_object(depth - 1) })
        }
    }

    #[test]
    fn canonical_value_deep_nesting_adversarial() {
        let v = deep_object(1000);
        assert!(canonical_value(&v).is_ok());
    }
}
