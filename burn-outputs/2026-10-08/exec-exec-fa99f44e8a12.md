# Burn execution exec-fa99f44e8a12

- ts: 2026-10-08T21:07:59Z
- lane: nvidia
- task_id: task-c470d90af666
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for rec in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d6b1d2816b9ff337
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20873
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fa99f44e8a12"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fa99f44e8a12.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_rec {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn rec_happy_path_basic() {
        let m = rec("claim", "c1", json!({}));
        assert_eq!(m.get("kind"), Some(&json!("claim")));
        assert_eq!(m.get("id"), Some(&json!("c1")));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_happy_path_with_extra() {
        let extra = json!({"foo": 1, "bar": "baz"});
        let m = rec("claim", "c1", extra);
        assert_eq!(m.get("kind"), Some(&json!("claim")));
        assert_eq!(m.get("id"), Some(&json!("c1")));
        assert_eq!(m.get("foo"), Some(&json!(1)));
        assert_eq!(m.get("bar"), Some(&json!("baz")));
        assert_eq!(m.len(), 4);
    }

    #[test]
    fn rec_boundary_extra_overwrites() {
        let extra = json!({"kind": "tampered", "id": "x", "extra": true});
        let m = rec("claim", "c1", extra);
        assert_eq!(m.get("kind"), Some(&json!("tampered")));
        assert_eq!(m.get("id"), Some(&json!("x")));
        assert_eq!(m.get("extra"), Some(&json!(true)));
        assert_eq!(m.len(), 3);
    }

    #[test]
    fn rec_error_path_non_object_extra_ignored() {
        let m = rec("claim", "c1", json!(["array"]));
        assert_eq!(m.get("kind"), Some(&json!("claim")));
        assert_eq!(m.get("id"), Some(&json!("c1")));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_error_path_null_extra_ignored() {
        let m = rec("claim", "c1", json!(null));
        assert_eq!(m.get("kind"), Some(&json!("claim")));
        assert_eq!(m.get("id"), Some(&json!("c1")));
        assert_eq!(m.len(), 2);
    }

    #[test]
    fn rec_adversarial_huge_nested_object() {
        let mut v = json!(null);
        for _ in 0..1000 {
            v = json!({"level": v});
        }
        let m = rec("claim", "c1", v);
        assert_eq!(m.get("kind"), Some(&json!("claim")));
        assert_eq!(m.get("id"), Some(&json!("c1")));
        assert_eq!(m.get("level"), Some(&v));
        assert_eq!(m.len(), 3);
    }
}
```
