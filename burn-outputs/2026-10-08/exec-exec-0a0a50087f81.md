# Burn execution exec-0a0a50087f81

- ts: 2026-10-08T20:52:52Z
- lane: nvidia
- task_id: task-4fcc0de90562
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for canonical in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 45f337d16be1a0cd
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12377
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0a0a50087f81"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0a0a50087f81.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn nested_arrays_preserve_order() {
        let v = json!({"a": [2,1], "c":{"b":3, "a":4}});
        assert_eq!(canonical(&v).unwrap(), r#"{"a":[2,1],"c":{"a":4,"b":3}}"#);
    }

    #[test]
    fn mixed_types() {
        let v = json!({"z": null, "a": true, "m": "hello"});
        assert_eq!(canonical(&v).unwrap(), r#"{"a":true,"m":"hello","z":null}"#);
    }

    #[test]
    fn top_level_array_error() {
        let v = json!([1,2,3]);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn float_rejected() {
        assert!(canonical(&json!({"x":1.5})).is_err());
    }

    #[test]
    fn adversarial_integer_rejected_due_to_is_f64_bug() {
        let v = json!({"answer": 42});
        assert!(canonical(&v).is_err(), "canonical incorrectly rejects integer numbers");
    }
}
