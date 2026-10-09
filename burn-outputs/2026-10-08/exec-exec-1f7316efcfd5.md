# Burn execution exec-1f7316efcfd5

- ts: 2026-10-08T20:45:06Z
- lane: nvidia
- task_id: task-1972c9544473
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for rec in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: bf7982a7e1eb4eba
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20468
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1f7316efcfd5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1f7316efcfd5.txt

## Output excerpt

#[cfg(test)]
mod tests_rec {
    use super::*;
    use serde_json::{json, Value, Map};

    #[test]
    fn rec_basic() {
        let m = rec("claim", "c1", json!({}));
        assert_eq!(m.get("kind"), Some(&Value::String("claim".into())));
        assert_eq!(m.get("id"), Some(&Value::String("c1".into())));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_merges_object() {
        let extra = json!({"foo": 1, "bar": "baz"});
        let m = rec("type", "id2", extra);
        assert_eq!(m.get("foo"), Some(&Value::Number(1.into())));
        assert_eq!(m.get("bar"), Some(&Value::String("baz".into())));
        assert_eq!(m.len(), 4); // kind, id, foo, bar
    }

    #[test]
    fn rec_ignores_non_object_extra() {
        let m = rec("kind", "id", json!(42));
        assert_eq!(m.len(), 2);
        assert!(m.get("0").is_none());
    }

    #[test]
    fn rec_overwrites_kind_id() {
        let extra = json!({"kind": "overridden", "id": "also", "extra": true});
        let m = rec("original_kind", "original_id", extra);
        assert_eq!(m.get("kind"), Some(&Value::String("overridden".into())));
        assert_eq!(m.get("id"), Some(&Value::String("also".into())));
        assert_eq!(m.get("extra"), Some(&Value::bool(true)));
        assert_eq!(m.len(), 3);
    }

    #[test]
    fn rec_large_strings() {
        let big = std::iter::repeat('a').take(10_000).collect::<String>();
        let extra = json!({"payload": big});
        let m = rec("note", "x", extra);
        assert_eq!(m["payload"], json!(big));
    }

    #[test]
    fn rec_adversarial_deep_nesting() {
        // Hostile caller supplies a deeply nested object; rec only iterates top-level keys.
        let mut extra = Map::new();
        let mut cur = &mut extra;
        for _ in 0..1000 {
            let next = Map::new();
            cur.insert("nest".into(), Value::Object(next));
            if let Value::Object(ref mut m) = cur.get_mut("nest").unwrap() {
                cur = m;
            }
        }
        let m = rec("k", "i", json!(extra));
        assert_eq!(m.get("nest"), Some(&Value::Object(extra)));
    }
}
