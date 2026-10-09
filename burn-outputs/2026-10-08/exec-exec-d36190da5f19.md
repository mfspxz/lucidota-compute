# Burn execution exec-d36190da5f19

- ts: 2026-10-08T20:36:44Z
- lane: nvidia
- task_id: task-8cc397cc2a15
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for canonical_value in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0e478cd3940ce451
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14332
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d36190da5f19"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d36190da5f19.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical_value(&v).unwrap(), json!({}));
    }

    #[test]
    fn nested_array_and_object() {
        let v = json!({"arr": [{"z":1,"a":2}, [3, {"b":2,"a":1}]]});
        let expected = json!({"arr": [{"a":2,"z":1}, [3, {"a":1,"b":2}]]});
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn boolean_and_null() {
        let v = json!({"bool":true,"null":null,"num":42});
        assert_eq!(canonical_value(&v).unwrap(), json!({"bool":true,"null":null,"num":42}));
    }

    #[test]
    fn rejects_float() {
        let v = json!({"x":1.5});
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn rejects_large_number_becomes_float() {
        let big = 10_000_000_000_000_000_000u64; // exceeds i64::MAX
        let v = json!(big);
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn adversarial_duplicate_keys_sorted() {
        // serde_json keeps the last duplicate; ensure sorting works on resulting map
        let v = json!({"z":9,"a":1,"z":2,"a":3}); // results in {"a":3,"z":2}
        let expected = json!({"a":3,"z":2});
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }
}
