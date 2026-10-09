# Burn execution exec-84917cec3c86

- ts: 2026-10-08T20:58:03Z
- lane: nvidia
- task_id: task-314dafb07d0a
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for canonical in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5b763e41e4680629
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12451
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-84917cec3c86"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-84917cec3c86.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical {
    use super::*;
    use serde_json::{json, Value, Map};

    #[test]
    fn empty_object_canonical() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn nested_array_preserves_order() {
        let v = json!({"nums":[3,1,2],"flags":[true,false]});
        // canonical sorts object keys, arrays stay as‑is
        let expected = r#"{"flags":[true,false],"nums":[3,1,2]}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn many_keys_sorted_lexicographically() {
        let mut m = Map::new();
        for i in 0..26 {
            let key = format!("{:02}", i);
            m.insert(key, json!(i));
        }
        let v = json!(m);
        let out = canonical(&v).unwrap();
        // verify first and last key order
        assert!(out.starts_with(r#"{"00":0,"01":1,"02":2,"03":3,"04":4,"05":5,"06":6,"07":7,"08":8,"09":9,"10":10,"11":11,"12":12,"13":13,"14":14,"15":15,"16":16,"17":17,"18":18,"19":19,"20":20,"21":21,"22":22,"23":23,"24":24,"25":25"#));
        assert_eq!(out, r#"{"00":0,"01":1,"02":2,"03":3,"04":4,"05":5,"06":6,"07":7,"08":8,"09":9,"10":10,"11":11,"12":12,"13":13,"14":14,"15":15,"16":16,"17":17,"18":18,"19":19,"20":20,"21":21,"22":22,"23":23,"24":24,"25":25}"#);
    }

    #[test]
    fn top_level_not_object_error() {
        let v = json!([]);
        assert!(canonical(&v).is_err());
        let v = json!(42);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn nested_float_rejected() {
        let v = json!({"a": {"b": 3.14}});
        assert!(canonical(&v).is_err());
        let v = json!([1, 2.0, 3]);
        // canonical_any will reject via canonical_value
        assert!(canonical_any(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_does_not_panic() {
        // Build a deeply nested object (depth 1000) – should not overflow stack
        let mut v: Value = json!(0);
        for _ in 0..1000 {
            v = json!({"x": v});
        }
        // The top level is an object, so canonical should succeed (though large)
        let res = canonical(&v);
        assert!(res.is_ok());
        // Ensure result is a string and starts with expected pattern
        let s = res.unwrap();
        assert!(s.starts_with(r#"{"x":"#));
        assert!(s.ends_with('}'));
    }
}
