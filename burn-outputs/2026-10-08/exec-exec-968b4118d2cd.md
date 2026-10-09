# Burn execution exec-968b4118d2cd

- ts: 2026-10-08T20:38:43Z
- lane: nvidia
- task_id: task-80a8a7dad9c8
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for canonical in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ea386ad98481f5f4
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19083
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-968b4118d2cd"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-968b4118d2cd.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical {
    use super::*;
    use serde_json::json;
    use serde_json::Map;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), "{}");
    }

    #[test]
    fn nested_array_with_objects() {
        let v = json!([{"b":2, "a":1}, {"d":4, "c":3}]);
        let expected = r#"[{"a":1,"b":2},{"c":3,"d":4}]"#;
        assert_eq!(canonical_any(&v).unwrap(), expected);
    }

    #[test]
    fn many_keys_sorted() {
        let mut map = Map::new();
        for i in 0..26 {
            let key = format!("{:02}", i);
            map.insert(key, json!(i));
        }
        let v = json!(map);
        let canon = canonical(&v).unwrap();
        let expected = r#"{"00":0,"01":1,"02":2,"03":3,"04":4,"05":5,"06":6,"07":7,"08":8,"09":9,"10":10,"11":11,"12":12,"13":13,"14":14,"15":15,"16":16,"17":17,"18":18,"19":19,"20":20,"21":21,"22":22,"23":23,"24":24,"25":25}"#;
        assert_eq!(canon, expected);
    }

    #[test]
    fn top_level_not_object() {
        let v = json!([1,2,3]);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn float_rejected() {
        let v = json!({"x":1.5});
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting() {
        let mut v = json!([]);
        for _ in 0..100 {
            v = json!([v]);
        }
        let res = canonical_any(&v);
        assert!(res.is_ok());
        let s = res.unwrap();
        assert_eq!(s.chars().filter(|&c| c == '[').count(), 100);
        assert_eq!(s.chars().filter(|&c| c == ']').count(), 100);
    }
}
