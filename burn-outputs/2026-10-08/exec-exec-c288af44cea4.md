# Burn execution exec-c288af44cea4

- ts: 2026-10-08T20:48:19Z
- lane: nvidia
- task_id: task-2a2a8504ef19
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for rec in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 055804157184460c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18887
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c288af44cea4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c288af44cea4.txt

## Output excerpt

#[cfg(test)]
mod tests_rec {
    use super::*;
    use serde_json::{json, Value};
    use serde_json::map::Map;

    #[test]
    fn rec_basic_object() {
        let extra = json!({"foo": 1, "bar": "baz"});
        let m: Map<String, Value> = rec("claim", "c1", extra);
        assert_eq!(m.get("kind"), Some(&json!("claim")));
        assert_eq!(m.get("id"), Some(&json!("c1")));
        assert_eq!(m.get("foo"), Some(&json!(1)));
        assert_eq!(m.get("bar"), Some(&json!("baz")));
        assert_eq!(m.len(), 4);
    }

    #[test]
    fn rec_empty_extra() {
        let extra = json!({});
        let m: Map<String, Value> = rec("assertion", "x", extra);
        assert_eq!(m.get("kind"), Some(&json!("assertion")));
        assert_eq!(m.get("id"), Some(&json!("x")));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_extra_with_null_values() {
        let extra = json!({"null": null, "num": 3.14, "bool": false});
        let m: Map<String, Value> = rec("claim", "c1", extra);
        assert_eq!(m.get("kind"), Some(&json!("claim")));
        assert_eq!(m.get("id"), Some(&json!("c1")));
        assert_eq!(m.get("null"), Some(&json!(null)));
        assert_eq!(m.get("num"), Some(&json!(3.14)));
        assert_eq!(m.get("bool"), Some(&json!(false)));
        assert_eq!(m.len(), 5);
    }

    #[test]
    fn rec_extra_string_ignored() {
        let extra = json!("just a string");
        let m: Map<String, Value> = rec("verification", "y", extra);
        assert_eq!(m.get("kind"), Some(&json!("verification")));
        assert_eq!(m.get("id"), Some(&json!("y")));
        assert_eq!(m.len(), 2);
        for (k, _) in m {
            assert!(k == "kind" || k == "id");
        }
    }

    #[test]
    fn rec_extra_array_ignored() {
        let extra = json!([1, 2, 3]);
        let m: Map<String, Value> = rec("claim", "c1", extra);
        assert_eq!(m.get("kind"), Some(&json!("claim")));
        assert_eq!(m.get("id"), Some(&json!("c1")));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_hostile_override_kind_id() {
        let extra = json!({"kind": "evil", "id": "hacked", "other": true});
        let m: Map<String, Value> = rec("claim", "c1", extra);
        assert_eq!(m.get("kind"), Some(&json!("evil")));
        assert_eq!(m.get("id"), Some(&json!("hacked")));
        assert_eq!(m.get("other"), Some(&json!(true)));
        assert_eq!(m.len(), 3);
    }
}
