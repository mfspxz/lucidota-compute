# Burn execution exec-dfe501858bf1

- ts: 2026-10-08T20:54:49Z
- lane: nvidia
- task_id: task-b5f9ede3c3d0
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for canonical_value in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 68afe443dcc897bd
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12461
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-dfe501858bf1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-dfe501858bf1.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn nested_arrays_sorted_keys() {
        let v = json!({"c":[{"z":9,"a":1}],"a":5});
        let expected = json!({"a":5,"c":[{"a":1,"z":9}]});
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn number_int_preserved() {
        let v = json!(42);
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn float_rejected() {
        let v = json!(3.14);
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn nested_float_in_array_rejected() {
        let v = json!({"arr":[1,2.0,3]});
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn adversarial_deep_recursion() {
        let mut v = json!(0);
        for _ in 0..1000 {
            v = json!({"inner": v});
        }
        assert!(canonical_value(&v).is_ok());
    }
}
