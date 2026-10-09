# Burn execution exec-e31c397c7103

- ts: 2026-10-08T20:11:37Z
- lane: nvidia
- task_id: task-b8fa1c424c1a
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for rec in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 82a3978228032f1c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20557
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e31c397c7103"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e31c397c7103.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_rec {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn rec_basic_happy() {
        let m = rec("claim", "c1", json!({}));
        assert_eq!(m.get("kind"), Some(&json!("claim")));
        assert_eq!(m.get("id"), Some(&json!("c1")));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_with_extra_object_happy() {
        let extra = json!({"foo": 1, "bar": "baz"});
        let m = rec("type", "id42", extra);
        assert_eq!(m.get("kind"), Some(&json!("type")));
        assert_eq!(m.get("id"), Some(&json!("id42")));
        assert_eq!(m.get("foo"), Some(&json!(1)));
        assert_eq!(m.get("bar"), Some(&json!(baz)));
        assert_eq!(m.len(), 4);
    }

    #[test]
    fn rec_unicode_boundary() {
        let kind = "😀claim";
        let id = "ïd-🚀";
        let extra = json!({"ñ": "value"});
        let m = rec(kind, id, extra);
        assert_eq!(m.get("kind"), Some(&json!(kind)));
        assert_eq!(m.get("id"), Some(&json!(id)));
        assert_eq!(m.get("ñ"), Some(&json!("value")));
        assert_eq!(m.len(), 3);
    }

    #[test]
    fn rec_extra_is_array_error_path() {
        // extra is an array; should be ignored
        let m = rec("kind", "id", json!(["a", "b"]));
        assert_eq!(m.get("kind"), Some(&json!("kind")));
        assert_eq!(m.get("id"), Some(&json!("id")));
        assert_eq!(m.len(), 2);
        // no array elements inserted
        assert!(!m.contains_key("0"));
    }

    #[test]
    fn rec_extra_is_number_error_path() {
        // extra is a number; should be ignored
        let m = rec("kind", "id", json!(42));
        assert_eq!(m.get("kind"), Some(&json!("kind")));
        assert_eq!(m.get("id"), Some(&json!("id")));
        assert_eq!(m.len(), 2);
        assert!(!m.contains_key("0"));
    }

    #[test]
    fn rec_adversarial_overwrite_keys() {
        // hostile caller supplies extra containing reserved keys
        let extra = json!({"kind": "overridden", "id": "also_overridden", "extra": true});
        let m = rec("original_kind", "original_id", extra);
        // later insert from extra overwrites earlier kind/id
        assert_eq!(m.get("kind"), Some(&json!("overridden")));
        assert_eq!(m.get("id"), Some(&json!("also_overridden")));
        assert_eq!(m.get("extra"), Some(&json!(true)));
        assert_eq!(m.len(), 3);
    }
}
```
