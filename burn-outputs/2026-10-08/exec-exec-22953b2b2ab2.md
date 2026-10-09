# Burn execution exec-22953b2b2ab2

- ts: 2026-10-08T20:23:29Z
- lane: nvidia
- task_id: task-db4da98fff3f
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for fold in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ff4137da7137e48d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22058
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-22953b2b2ab2"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-22953b2b2ab2.txt

## Output excerpt

#[cfg(test)]
mod tests_fold {
    use super::*;
    use serde_json::{json, Map, Value};

    fn entry(kind: &str, fields: Vec<(&str, Value)>) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("kind".to_string(), json!(kind));
        for (k, v) in fields {
            m.insert(k.to_string(), v);
        }
        m
    }

    #[test]
    fn test_fold_simple_claim() {
        let entries = vec![
            entry("claim", vec![
                ("id", json!("c1")),
                ("text", json!("The sky is blue.")),
                ("subject", json!("weather")),
            ]),
        ];
        let result = fold(&entries).expect("fold failed");
        assert_eq!(result.len(), 1);
        let claim = result.get("c1").expect("claim missing");
        assert_eq!(claim.text, "The sky is blue.");
        assert_eq!(claim.subject.as_ref(), "weather");
        for dim in super::DIMS {
            assert_eq!(claim.dims.get(dim).expect("dim missing"), &super::DimState::Unknown);
        }
    }

    #[test]
    fn test_fold_assertion_moves_unknown_to_asserted() {
        let entries = vec![
            entry("claim", vec![
                ("id", json!("c1")),
                ("text", json!("Claim")),
                ("subject", json!("sub")),
            ]),
            entry("assertion", vec![
                ("claim_id", json!("c1")),
                ("state", json!("existence")),
            ]),
        ];
        let result = fold(&entries).expect("fold failed");
        let claim = result.get("c1").expect("claim missing");
        assert_eq!(claim.dims.get("existence").expect("dim missing"), &super::DimState::Asserted);
        for dim in super::DIMS {
            if dim != &"existence" {
                assert_eq!(claim.dims.get(dim).expect("dim missing"), &super::DimState::Unknown);
            }
        }
    }

    #[test]
    fn test_fold_verification_sets_result() {
        let entries = vec![
            entry("claim", vec![
                ("id", json!("c
