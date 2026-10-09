# Burn execution exec-0c88a1ee26a8

- ts: 2026-10-08T20:54:42Z
- lane: nvidia
- task_id: task-21e0be3856e2
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for rec in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 91ff9274608d300d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13535
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0c88a1ee26a8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0c88a1ee26a8.txt

## Output excerpt

#[cfg(test)]
mod tests_rec {
    use super::rec;
    use serde_json::{json, Map, Value};

    #[test]
    fn rec_happy_minimal() {
        let m = rec("claim", "c1", json!({}));
        assert_eq!(m.get("kind"), Some(&json!("claim")));
        assert_eq!(m.get("id"), Some(&json!("c1")));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_happy_with_extra() {
        let extra = json!({"foo": 1, "bar": true});
        let m = rec("type", "id123", extra);
        assert_eq!(m.get("kind"), Some(&json!("type")));
        assert_eq!(m.get("id"), Some(&json!("id123")));
        assert_eq!(m.get("foo"), Some(&json!(1)));
        assert_eq!(m.get("bar"), Some(&json!(true)));
        assert_eq!(m.len(), 4);
    }

    #[test]
    fn rec_boundary_unicode_and_long_strings() {
        let kind = "🀰αβγ";
        let id = "🚀🚀🚀".repeat(100);
        let extra = json!({"note": "café", "empty": ""});
        let m = rec(kind, id, extra);
        assert_eq!(m.get("kind"), Some(&json!(kind)));
        assert_eq!(m.get("id"), Some(&json!(id)));
        assert_eq!(m.get("note"), Some(&json!("café")));
        assert_eq!(m.get("empty"), Some(&json!("")));
        assert_eq!(m.len(), 4);
    }

    #[test]
    fn rec_extra_is_array() {
        let m = rec("k", "i", json!(["a", "b"]));
        assert_eq!(m.len(), 2);
        assert_eq!(m.get("kind"), Some(&json!("k")));
        assert_eq!(m.get("id"), Some(&json!("i")));
        assert!(!m.contains_key("0"));
    }

    #[test]
    fn rec_extra_is_string() {
        let m = rec("k", "i", json!("plain"));
        assert_eq!(m.len(), 2);
        assert_eq!(m.get("kind"), Some(&json!("k")));
        assert_eq!(m.get("id"), Some(&json!("i")));
    }

    #[test]
    fn rec_adversarial_overrides() {
        let extra = json!({"kind": "overridden", "id": "also", "extra": 42});
        let m = rec("original_kind", "original_id", extra);
        assert_eq!(m.get("kind"), Some(&json!("overridden")));
        assert_eq!(m.get("id"), Some(&json!("also")));
        assert_eq!(m.get("extra"), Some(&json!(42)));
        assert_eq!(m.len(), 3);
    }
}
