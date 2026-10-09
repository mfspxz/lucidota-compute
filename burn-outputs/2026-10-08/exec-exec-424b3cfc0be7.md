# Burn execution exec-424b3cfc0be7

- ts: 2026-10-08T20:38:38Z
- lane: nvidia
- task_id: task-1f6aeaba3f26
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for rec in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c5456670aee0bb15
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19933
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-424b3cfc0be7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-424b3cfc0be7.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_rec {
    use super::*;
    use serde_json::{Map, Value, json};

    #[test]
    fn rec_basic_works() {
        let m = rec("claim", "c1", json!({"text": "t"}));
        assert_eq!(m.get("kind"), Some(&Value::String("claim".into())));
        assert_eq!(m.get("id"), Some(&Value::String("c1".into())));
        assert_eq!(m.get("text"), Some(&Value::String("t".into())));
        assert_eq!(m.len(), 3);
    }

    #[test]
    fn rec_empty_extra() {
        let m = rec("claim", "c1", json!({}));
        assert_eq!(m.get("kind"), Some(&Value::String("claim".into())));
        assert_eq!(m.get("id"), Some(&Value::String("c1".into())));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_large_extra_boundary() {
        let mut extra = Map::new();
        for i in 0..1000 {
            extra.insert(format!("key{}", i), Value::from(i));
        }
        let m = rec("claim", "c1", Value::Object(extra));
        assert_eq!(m.get("kind"), Some(&Value::String("claim".into())));
        assert_eq!(m.get("id"), Some(&Value::String("c1".into())));
        assert_eq!(m.get("key0"), Some(&Value::from(0)));
        assert_eq!(m.get("key999"), Some(&Value::from(999)));
        assert_eq!(m.len(), 2 + 1000);
    }

    #[test]
    fn rec_extra_non_object_ignored() {
        let m = rec("claim", "c1", json!("not an object"));
        assert_eq!(m.get("kind"), Some(&Value::String("claim".into())));
        assert_eq!(m.get("id"), Some(&Value::String("c1".into())));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_extra_overwrites_kind_id() {
        let mut extra = Map::new();
        extra.insert("kind".into(), json!("overridden"));
        extra.insert("id".into(), json!("overridden_id"));
        let m = rec("claim", "c1", Value::Object(extra));
        assert_eq!(m.get("kind"), Some(&Value::String("overridden".into())));
        assert_eq!(m.get("id"), Some(&Value::String("overridden_id".into())));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_adversarial_hostile_caller() {
        let mut extra = Map::new();
        for i in 0..100_000 {
            extra.insert(format!("k{}", i), json!(i));
        }
        let m = rec("claim", "c1", Value::Object(extra));
        assert_eq!(m.len(), 2 + 100_000);
    }
}
```
