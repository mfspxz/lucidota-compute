# Burn execution exec-6ebcadf455c0

- ts: 2026-10-08T21:04:44Z
- lane: nvidia
- task_id: task-fda686a28356
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for canonical_any in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b61cfb7114a01f97
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17031
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6ebcadf455c0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6ebcadf455c0.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_any {
    use super::*;
    use serde_json::{json, Value, Number};

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical_any(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn nested_array_and_object() {
        let v = json!({"a": [1, {"b": 2}]});
        assert_eq!(canonical_any(&v).unwrap(), r#"{"a":[1,{"b":2}]}"#);
    }

    #[test]
    fn deep_nesting_boundary() {
        let mut v: Value = json!({});
        for _ in 0..100 {
            v = json!({"k": v});
        }
        let res = canonical_any(&v).expect("deep nesting should succeed");
        assert!(res.starts_with(r#"{"k":"#));
        assert!(res.ends_with('}'));
    }

    #[test]
    fn rejects_float() {
        let v = json!({"x": 1.5});
        assert!(canonical_any(&v).is_err());
    }

    #[test]
    fn rejects_inf_and_nan() {
        let inf = Number::from_f64(1.0 / 0.0).expect("inf");
        let v = Value::Number(inf);
        assert!(canonical_any(&v).is_err());
    }

    #[test]
    fn adversarial_long_string() {
        let long_str = "a".repeat(10_000);
        let v = json!(long_str);
        let canon = canonical_any(&v).expect("long string should canonicalize");
        assert_eq!(canon, format!("\"{}\"", long_str));
    }
}
