# Burn execution exec-594c1a03b435

- ts: 2026-10-08T20:49:16Z
- lane: nvidia
- task_id: task-2391d6d34a6d
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for fold in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f36b8981120ad151
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19023
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-594c1a03b435"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-594c1a03b435.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_fold {
    use super::*;
    use serde_json::{Map, Value, Number};
    use std::collections::BTreeMap;

    fn obj(fields: (&'static str, Value)[]) -> Map<String, Value> {
        let mut m = Map::new();
        for (k, v) in fields {
            m.insert(k.to_string(), v);
        }
        m
    }

    #[test]
    fn test_simple_claim_and_assertion() {
        let claim_e = obj(&[
            ("kind", Value::String("claim".into())),
            ("id", Value::String("c1".into())),
            ("text", Value::String("The sky is blue".into())),
            ("subject", Value::String("sky".into())),
        ]);
        let assert_e = obj(&[
            ("kind", Value::String("assertion".into())),
            ("claim_id", Value::String("c1".into())),
            ("state", Value::String("existence".into())),
        ]);
        let entries = vec![claim_e, assert_e];
        let res = fold(&entries).expect("fold should succeed");
        let claim = res.get("c1").expect("claim c1 present");
        assert_eq!(claim.text, "The sky is blue");
        assert_eq!(claim.subject.as_ref(), "sky");
        assert_eq!(claim.dims.get("existence"), Some(&DimState::Asserted));
        assert_eq!(claim.dims.get("timeliness"), Some(&DimState::Unknown));
        assert_eq!(claim.dims.get("authenticity"), Some(&DimState::Unknown));
    }

    #[test]
    fn test_verification_updates_dimension() {
        let claim_e = obj(&[
            ("kind", Value::String("claim".into())),
            ("id", Value::String("c2".into())),
            ("text", Value::String("Water boils at 100°C".into())),
            ("subject", Value::String("water".into())),
        ]);
        let assert_e = obj(&[
            ("kind", Value::String("assertion".into())),
            ("claim_id", Value::String("c2".into())),
            ("state", Value::String("existence".into())),
        ]);
        let verify_e = obj(&[
            ("kind", Value::String("verification".into())),
            ("claim_id", Value::String("c2".into())),
            ("state", Value::String("existence".into())),
            ("result", Value::String("
