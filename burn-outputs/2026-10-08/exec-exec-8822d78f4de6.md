# Burn execution exec-8822d78f4de6

- ts: 2026-10-08T20:32:09Z
- lane: nvidia
- task_id: task-c1ad718e50fe
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for rec in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ff01af63078c932c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18954
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8822d78f4de6"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8822d78f4de6.txt

## Output excerpt

#[cfg(test)]
mod tests_rec {
    use super::rec;
    use serde_json::{json, Map, Value};

    #[test]
    fn rec_happy_path_basic() {
        let m = rec("claim", "c1", json!({"text": "t", "num": 42}));
        assert_eq!(m.get("kind"), Some(&json!("claim")));
        assert_eq!(m.get("id"), Some(&json!("c1")));
        assert_eq!(m.get("text"), Some(&json!("t")));
        assert_eq!(m.get("num"), Some(&json!(42)));
        assert_eq!(m.len(), 4);
    }

    #[test]
    fn rec_boundary_empty_extra() {
        let m = rec("node", "n0", json!({}));
        assert_eq!(m.get("kind"), Some(&json!("node")));
        assert_eq!(m.get("id"), Some(&json!("n0")));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_boundary_extra_non_object_ignored() {
        let m = rec("type", "id", json!(["array", 1]));
        assert_eq!(m.get("kind"), Some(&json!("type")));
        assert_eq!(m.get("id"), Some(&json!("id")));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_error_path_null_extra() {
        let m = rec("kind", "id", json!(null));
        assert_eq!(m.get("kind"), Some(&json!("kind")));
        assert_eq!(m.get("id"), Some(&json!("id")));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_error_path_extra_with_special_keys() {
        let mut extra = Map::new();
        extra.insert("kind".to_string(), json!("overridden"));
        extra.insert("id".to_string(), json!("overridden"));
        extra.insert("prev_hash".to_string(), json!("should_not_matter"));
        let m = rec("original_kind", "original_id", Value::Object(extra));
        assert_eq!(m.get("kind"), Some(&json!("overridden")));
        assert_eq!(m.get("id"), Some(&json!("overridden")));
        assert_eq!(m.get("prev_hash"), Some(&json!("should_not_matter")));
        assert_eq!(m.len(), 3);
    }

    #[test]
    fn rec_adversarial_hostile_caller_can_spoof_kind_and_id() {
        // A hostile caller supplies extra fields that masquerade as the record's kind/id.
        let mut extra = Map::new();
        extra.insert("kind".to_string(), json!("claim"));
        extra.insert("id".to_string(), json!("c1"));
        extra.insert("payload".to_string(), json!("malicious"));
        let m = rec("benign", "benign_id", Value::Object(extra));
        // The inserted kind/id from extra win, demonstrating the spoof.
        assert_eq!(m.get("kind"), Some(&json!("claim")));
        assert_eq!(m.get("id"), Some(&json!("c1")));
        assert_eq!(m.get("payload"), Some(&json!("malicious")));
        assert_eq!(m.len(), 3);
    }
}
