# Burn execution exec-f7913f344baf

- ts: 2026-10-08T20:22:27Z
- lane: nvidia
- task_id: task-93d454922d3c
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for rec in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 093119c7456969f7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17822
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f7913f344baf"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f7913f344baf.txt

## Output excerpt

#[cfg(test)]
mod tests_rec {
    use super::rec;
    use serde_json::{Value, Map};

    #[test]
    fn rec_basic() {
        let extra = serde_json::json!({"foo": 1, "bar": true});
        let m = rec("claim", "c1", extra);
        assert_eq!(m.get("kind"), Some(&Value::String("claim".into())));
        assert_eq!(m.get("id"), Some(&Value::String("c1".into())));
        assert_eq!(m.get("foo"), Some(&Value::Number(1.into())));
        assert_eq!(m.get("bar"), Some(&Value::Bool(true)));
        assert_eq!(m.len(), 4);
    }

    #[test]
    fn rec_empty_extra() {
        let m = rec("assertion", "x", serde_json::Value::Null);
        assert_eq!(m.get("kind"), Some(&Value::String("assertion".into())));
        assert_eq!(m.get("id"), Some(&Value::String("x".into())));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_extra_overwrites_kind_id() {
        let extra = serde_json::json!({"kind": "tampered", "id": "hacked", "extra": "value"});
        let m = rec("claim", "c1", extra);
        assert_eq!(m.get("kind"), Some(&Value::String("tampered".into())));
        assert_eq!(m.get("id"), Some(&Value::String("hacked".into())));
        assert_eq!(m.get("extra"), Some(&Value::String("value".into())));
        assert_eq!(m.len(), 3);
    }

    #[test]
    fn rec_non_object_extra_no_insert() {
        let extra = serde_json::json!([1, 2, 3]);
        let m = rec("verification", "y", extra);
        assert_eq!(m.get("kind"), Some(&Value::String("verification".into())));
        assert_eq!(m.get("id"), Some(&Value::String("y".into())));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_extra_with_nested_object() {
        let extra = serde_json::json!({"nested": {"a": 1}, "list": [1, 2]});
        let m = rec("claim", "c1", extra);
        assert_eq!(m.get("nested"), Some(&serde_json::json!({"a": 1})));
        assert_eq!(m.get("list"), Some(&serde_json::json!([1, 2])));
        assert_eq!(m.len(), 4);
    }

    #[test]
    fn rec_adversarial_empty_key_and_override() {
        let extra = serde_json::json!({"": "empty", "kind": "should_override"});
        let m = rec("claim", "c1", extra);
        assert_eq!(m.get(""), Some(&Value::String("empty".into())));
        assert_eq!(m.get("kind"), Some(&Value::String("should_override".into())));
        assert_eq!(m.len(), 3);
    }
}
