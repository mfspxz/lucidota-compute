# Burn execution exec-12ac32cce1f9

- ts: 2026-10-08T20:48:32Z
- lane: nvidia
- task_id: task-3af42a2b03ef
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for canonical_any in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8bb80ec48ae2c270
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25470
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-12ac32cce1f9"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-12ac32cce1f9.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_any {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical_any(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn nested_sorted_no_whitespace() {
        let v = json!({"z":1,"a":{"y":2,"b":3},"c":[5,4,{"x":9,"a":0}]});
        let expected = r#"{"a":{"b":2,"y":3},"c":[5,4,{"a":0,"x":9}],"z":1}"#;
        assert_eq!(canonical_any(&v).unwrap(), expected);
    }

    #[test]
    fn boundary_max_int() {
        let v = json!({"big": 9223372036854775807}); // i64::MAX
        assert_eq!(canonical_any(&v).unwrap(), r#"{"big":9223372036854775807}"#);
    }

    #[test]
    fn error_float() {
        let v = json!({"x":1.5});
        assert!(canonical_any(&v).is_err());
    }

    #[test]
    fn error_non_integer_number() {
        let v = json!({"x":0.1});
        assert!(canonical_any(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting() {
        let mut v = serde_json::Value::Array(vec![]);
        for _ in 0..1000 {
            v = serde_json::Value::Array(vec![v]);
        }
        let res = canonical_any(&v);
        assert!(res.is_ok(), "deep nesting should not cause panic");
        let s = res.unwrap();
        assert_eq!(s.chars().filter(|&c| c == '[').count(), 1000);
        assert_eq!(s.chars().filter(|&c| c == ']').count(), 1000);
    }
}
