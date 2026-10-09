# Burn execution exec-afcc1d953bb1

- ts: 2026-10-08T20:35:19Z
- lane: nvidia
- task_id: task-13a4b730b2c9
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for rec in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: cccc5fec2bb9e00e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15515
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-afcc1d953bb1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-afcc1d953bb1.txt

## Output excerpt

#[cfg(test)]
mod tests_rec {
    use super::*;
    use serde_json::{json, Value, Map};

    #[test]
    fn rec_basic() {
        let m = rec("claim", "c1", json!({}));
        assert_eq!(m.get("kind"), Some(&json!("claim")));
        assert_eq!(m.get("id"), Some(&json!("c1")));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_with_extra() {
        let extra = json!({ "text": "t", "number": 42 });
        let m = rec("claim", "c1", extra);
        assert_eq!(m.get("kind"), Some(&json!("claim")));
        assert_eq!(m.get("id"), Some(&json!("c1")));
        assert_eq!(m.get("text"), Some(&json!("t")));
        assert_eq!(m.get("number"), Some(&json!(42)));
        assert_eq!(m.len(), 4);
    }

    #[test]
    fn rec_extra_overwrites_fields() {
        let extra = json!({ "kind": "evil", "id": "x", "foo": "bar" });
        let m = rec("claim", "c1", extra);
        assert_eq!(m.get("kind"), Some(&json!("evil")));
        assert_eq!(m.get("id"), Some(&json!("x")));
        assert_eq!(m.get("foo"), Some(&json!("bar")));
        assert_eq!(m.len(), 3);
    }

    #[test]
    fn rec_extra_non_object_is_ignored() {
        let m = rec("claim", "c1", json!("not an object"));
        assert_eq!(m.get("kind"), Some(&json!("claim")));
        assert_eq!(m.get("id"), Some(&json!("c1")));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_extra_array_is_ignored() {
        let m = rec("claim", "c1", json!([1,2,3]));
        assert_eq!(m.get("kind"), Some(&json!("claim")));
        assert_eq!(m.get("id"), Some(&json!("c1")));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_extra_duplicate_keys() {
        let extra = json!({ "text": "first", "text": "second" });
        let m = rec("claim", "c1", extra);
        assert_eq!(m.get("text"), Some(&json!("second")));
    }
}
