# Burn execution exec-c87ecd88beaf

- ts: 2026-10-08T21:01:25Z
- lane: nvidia
- task_id: task-1f11432394e2
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for rec in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2f2ab2e98c491f63
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21247
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c87ecd88beaf"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c87ecd88beaf.txt

## Output excerpt

#[cfg(test)]
mod tests_rec {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn rec_happy_with_empty_extra() {
        let m = rec("claim", "c1", Value::Null);
        assert_eq!(m.get("kind"), Some(&Value::String("claim".into())));
        assert_eq!(m.get("id"), Some(&Value::String("c1".into())));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_happy_with_flat_extra() {
        let extra = json!({ "foo": 1, "bar": "baz" });
        let m = rec("claim", "c1", extra);
        assert_eq!(m.get("kind"), Some(&Value::String("claim".into())));
        assert_eq!(m.get("id"), Some(&Value::String("c1".into())));
        assert_eq!(m.get("foo"), Some(&Value::Number(1.into())));
        assert_eq!(m.get("bar"), Some(&Value::String("baz".into())));
        assert_eq!(m.len(), 4);
    }

    #[test]
    fn rec_happy_with_nested_extra_and_unicode() {
        let extra = json!({
            "nested": { "a": 1 },
            "list": [1,2,3],
            "unicode": "😀",
            "empty_string": ""
        });
        let m = rec("claim", "c1", extra);
        assert_eq!(m.get("kind"), Some(&Value::String("claim".into())));
        assert_eq!(m.get("id"), Some(&Value::String("c1".into())));
        assert!(m.get("nested").unwrap().is_object());
        assert_eq!(m.get("list").unwrap().as_array().unwrap().len(), 3);
        assert_eq!(m.get("unicode").unwrap().as_str().unwrap(), "😀");
        assert_eq!(m.get("empty_string").unwrap().as_str().unwrap(), "");
        assert_eq!(m.len(), 6);
    }

    #[test]
    fn rec_error_extra_is_array() {
        let extra = json!([1,2,3]);
        let m = rec("claim", "c1", extra);
        assert_eq!(m.get("kind"), Some(&Value::String("claim".into())));
        assert_eq!(m.get("id"), Some(&Value::String("c1".into())));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_error_extra_is_string() {
        let extra = json!("not an object");
        let m = rec("claim", "c1", extra);
        assert_eq!(m.get("kind"), Some(&Value::String("claim".into())));
        assert_eq!(m.get("id"), Some(&Value::String("c1".into())));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_adversarial_overwrite_kind_and_id() {
        let extra = json!({ "kind": "tampered", "id": "tampered-id", "other": 42 });
        let m = rec("claim", "c1", extra);
        assert_eq!(m.get("kind"), Some(&Value::String("tampered".into())));
        assert_eq!(m.get("id"), Some(&Value::String("tampered-id".into())));
        assert_eq!(m.get("other"), Some(&Value::Number(42.into())));
        assert_eq!(m.len(), 3);
    }
}
