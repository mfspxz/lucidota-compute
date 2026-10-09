# Burn execution exec-9f7ae3573695

- ts: 2026-10-08T20:25:43Z
- lane: nvidia
- task_id: task-ce1d4921678e
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for rec in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5a9f40f66261f819
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19578
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9f7ae3573695"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9f7ae3573695.txt

## Output excerpt

#[cfg(test)]
mod tests_rec {
    use super::*;
    use serde_json::{json, Value, Map};

    #[test]
    fn rec_happy_path_basic() {
        let m = rec("claim", "c1", json!({}));
        assert_eq!(m.get("kind"), Some(&json!("claim")));
        assert_eq!(m.get("id"), Some(&json!("c1")));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_happy_path_extra_merge() {
        let extra = json!({"foo": 1, "bar": true});
        let m = rec("type", "id2", extra);
        assert_eq!(m.get("kind"), Some(&json!("type")));
        assert_eq!(m.get("id"), Some(&json!("id2")));
        assert_eq!(m.get("foo"), Some(&json!(1)));
        assert_eq!(m.get("bar"), Some(&json!(true)));
        assert_eq!(m.len(), 4);
    }

    #[test]
    fn rec_boundary_extra_overwrites() {
        let extra = json!({"kind": "overridden", "id": "also", "extra": "value"});
        let m = rec("original_kind", "original_id", extra);
        assert_eq!(m.get("kind"), Some(&json!("overridden")));
        assert_eq!(m.get("id"), Some(&json!("also")));
        assert_eq!(m.get("extra"), Some(&json!("value")));
        assert_eq!(m.len(), 3);
    }

    #[test]
    fn rec_error_path_non_object_extra_ignored() {
        let m = rec("kind", "id", json!("not an object"));
        assert_eq!(m.get("kind"), Some(&json!("kind")));
        assert_eq!(m.get("id"), Some(&json!("id")));
        assert_eq!(m.len(), 2);
        assert!(!m.contains_key("0"));
    }

    #[test]
    fn rec_error_path_extra_is_number() {
        let m = rec("a", "b", json!(42));
        assert_eq!(m.len(), 2);
        assert_eq!(m.get("kind"), Some(&json!("a")));
        assert_eq!(m.get("id"), Some(&json!("b")));
    }

    #[test]
    fn rec_adversarial_hostile_many_keys() {
        let mut map = Map::new();
        for i in 0..10_000usize {
            map.insert(format!("key_{}", i), json!(i));
        }
        let extra = Value::Object(map);
        let m = rec("kind", "id", extra);
        assert_eq!(m.get("kind"), Some(&json!("kind")));
        assert_eq!(m.get("id"), Some(&json!("id")));
        assert_eq!(m.get("key_0"), Some(&json!(0)));
        assert_eq!(m.get("key_9999"), Some(&json!(9999)));
        assert_eq!(m.len(), 10_002);
    }
}
