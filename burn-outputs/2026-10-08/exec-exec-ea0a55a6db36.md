# Burn execution exec-ea0a55a6db36

- ts: 2026-10-08T20:58:00Z
- lane: nvidia
- task_id: task-37011d6cff52
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for rec in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: fc44d3c23e6605a0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14282
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ea0a55a6db36"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ea0a55a6db36.txt

## Output excerpt

#[cfg(test)]
mod tests_rec {
    use super::*;
    use serde_json::{json, Value, Map};

    #[test]
    fn rec_happy_claim() {
        let extra = json!({ "text": "hello", "num": 5 });
        let m = super::rec("claim", "c1", extra);
        assert_eq!(m.get("kind"), Some(&json!("claim")));
        assert_eq!(m.get("id"), Some(&json!("c1")));
        assert_eq!(m.get("text"), Some(&json!("hello")));
        assert_eq!(m.get("num"), Some(&json!(5)));
        assert_eq!(m.len(), 4);
    }

    #[test]
    fn rec_boundary_empty_extra() {
        let m = super::rec("assertion", "a1", json!({}));
        assert_eq!(m.get("kind"), Some(&json!("assertion")));
        assert_eq!(m.get("id"), Some(&json!("a1")));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_boundary_nested_extra() {
        let extra = json!({ "obj": { "inner": 1 }, "arr": [1,2,3] });
        let m = super::rec("verification", "v1", extra);
        assert_eq!(m.get("kind"), Some(&json!("verification")));
        assert_eq!(m.get("id"), Some(&json!("v1")));
        assert_eq!(m.get("obj"), Some(&json!({ "inner": 1 })));
        assert_eq!(m.get("arr"), Some(&json!([1,2,3])));
        assert_eq!(m.len(), 4);
    }

    #[test]
    fn rec_error_nonobject_extra_string() {
        let m = super::rec("claim", "x", json!("not an object"));
        assert_eq!(m.get("kind"), Some(&json!("claim")));
        assert_eq!(m.get("id"), Some(&json!("x")));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_error_nonobject_extra_number() {
        let m = super::rec("claim", "x", json!(42));
        assert_eq!(m.get("kind"), Some(&json!("claim")));
        assert_eq!(m.get("id"), Some(&json!("x")));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_adversarial_override_kind_id() {
        let extra = json!({ "kind": "evil", "id": "hacked", "extra": true });
        let m = super::rec("claim", "good", extra);
        assert_eq!(m.get("kind"), Some(&json!("evil")));
        assert_eq!(m.get("id"), Some(&json!("hacked")));
        assert_eq!(m.get("extra"), Some(&json!(true)));
        assert_eq!(m.len(), 3);
    }
}
