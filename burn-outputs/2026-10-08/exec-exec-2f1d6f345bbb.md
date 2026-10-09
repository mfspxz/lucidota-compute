# Burn execution exec-2f1d6f345bbb

- ts: 2026-10-08T20:41:55Z
- lane: nvidia
- task_id: task-67ce9f0a6915
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for rec in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 07d0508f2e17ff3c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23045
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2f1d6f345bbb"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2f1d6f345bbb.txt

## Output excerpt

#[cfg(test)]
mod tests_rec {
    use super::*;
    use serde_json::{json, Value, Map};

    #[test]
    fn rec_basic_object_extra() {
        let m = rec("claim", "c1", json!({ "text": "t", "subject": "s" }));
        assert_eq!(m.get("kind"), Some(&json!("claim")));
        assert_eq!(m.get("id"), Some(&json!("c1")));
        assert_eq!(m.get("text"), Some(&json!("t")));
        assert_eq!(m.get("subject"), Some(&json!("s")));
        assert_eq!(m.len(), 4);
    }

    #[test]
    fn rec_empty_extra() {
        let m = rec("assertion", "x", json!(null));
        assert_eq!(m.get("kind"), Some(&json!("assertion")));
        assert_eq!(m.get("id"), Some(&json!("x")));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_extra_overwrites_kind_id() {
        let mut extra = Map::new();
        extra.insert("kind".into(), json!("overridden"));
        extra.insert("id".into(), json!("overridden-id"));
        extra.insert("foo".into(), json!("bar"));
        let m = rec("original-kind", "original-id", json!(extra));
        assert_eq!(m.get("kind"), Some(&json!("overridden")));
        assert_eq!(m.get("id"), Some(&json!("overridden-id")));
        assert_eq!(m.get("foo"), Some(&json!("bar")));
        assert_eq!(m.len(), 3);
    }

    #[test]
    fn rec_non_object_extra() {
        let m = rec("verification", "y", json!("just a string"));
        assert_eq!(m.get("kind"), Some(&json!("verification")));
        assert_eq!(m.get("id"), Some(&json!("y")));
        assert_eq!(m.len(), 2); // no extra fields merged
    }

    #[test]
    fn rec_large_extra() {
        let mut extra = Map::new();
        for i in 0..10_000 {
            extra.insert(format!("key{i}"), json!(i));
        }
        let m = rec("claim", "big", json!(extra));
        assert_eq!(m.get("kind"), Some(&json!("claim")));
        assert_eq!(m.get("id"), Some(&json!("big")));
        // spot-check a few entries
        assert_eq!(m.get("key0"), Some(&json!(0)));
        assert_eq!(m.get("key9999"), Some(&json!(9999)));
        assert_eq!(m.len(), 2 + 10_000);
    }

    #[test]
    fn rec_adversarial_deep_nesting() {
        // Build a deeply nested object (depth 1000) to test resistance to stack overflow
        let mut deep = json!({});
        let mut cur = &mut deep;
        for _ in 0..1000 {
            if let Value::Object(map) = cur {
                let mut next = Map::new();
                next.insert("next".into(), json!({}));
                map.insert("nest".into(), json!(next));
                if let Value::Object(next_map) = map.get_mut("nest").unwrap() {
                    cur = next_map;
                } else {
                    panic!("unexpected type");
                }
            } else {
                panic!("expected object");
            }
        }
        // Should not panic; extra is object, fields merged
        let m = rec("test", "deep", deep);
        assert_eq!(m.get("kind"), Some(&json!("test")));
        assert_eq!(m.get("id"), So
