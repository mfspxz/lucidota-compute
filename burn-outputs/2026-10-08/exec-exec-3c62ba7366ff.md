# Burn execution exec-3c62ba7366ff

- ts: 2026-10-08T20:29:59Z
- lane: nvidia
- task_id: task-4db992d9a713
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for fold in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2120086612204647
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25861
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3c62ba7366ff"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3c62ba7366ff.txt

## Output excerpt

#[cfg(test)]
mod tests_fold {
    use super::*;
    use serde_json::json;
    use std::collections::BTreeMap;

    fn entry(kind: &str, fields: Vec<(&str, serde_json::Value)>) -> BTreeMap<String, serde_json::Value> {
        let mut m = BTreeMap::new();
        m.insert("kind".to_string(), json!(kind));
        for (k, v) in fields {
            m.insert(k.to_string(), v);
        }
        m
    }

    #[test]
    fn test_happy_claim_only() {
        let entries = vec![
            entry("claim", vec![
                ("id", json!("c1")),
                ("text", json!("hello")),
                ("subject", json!("subj")),
            ])
        ];
        let res = fold(&entries).expect("fold succeeded");
        assert_eq!(res.len(), 1);
        let claim = res.get("c1").unwrap();
        assert_eq!(claim.text, "hello");
        assert_eq!(claim.subject, "subj");
        for dim in DIMS {
            assert_eq!(claim.dims.get(dim).unwrap(), &DimState::Unknown);
        }
    }

    #[test]
    fn test_happy_assertion_and_verification() {
        let entries = vec![
            entry("claim", vec![
                ("id", json!("c1")),
                ("text", json!("t")),
                ("subject", json!("s")),
            ]),
            entry("assertion", vec![
                ("claim_id", json!("c1")),
                ("state", json!("existence")),
            ]),
            entry("verification", vec![
                ("claim_id", json!("c1")),
                ("state", json!("existence")),
                ("result", json!("true")),
            ]),
        ];
        let res = fold(&entries).expect("fold succeeded");
        let claim = res.get("c1").unwrap();
        assert_eq!(claim.dims.get("existence").unwrap(), &DimState::Verified);
        assert!(claim.last_verification.contains_key("existence"));
    }

    #[test]
    fn test_happy_boundary_noop_assertion() {
        let entries = vec![
            entry("claim", vec![
                ("id", json!("c1")),
                ("text", json!("t")),
                ("subject", json!("s")),
            ]),
            entry("assertion", vec![
                ("claim_id", json!("c1")),
                ("state", json!("existence")),
            ]),
            entry("assertion", vec![
                ("claim_id", json!("c1")),
                ("state", json!("existence")),
            ]),
        ];
        let res = fold(&entries).expect("fold succeeded");
        let claim = res.get("c1").unwrap();
        assert_eq!(claim.dims.get("existence").unwrap(), &DimState::Asserted);
    }

    #[test]
    fn test_error_duplicate_claim() {
        let entries = vec![
            entry("claim", vec![
                ("id", json!("c1")),
                ("text", json!("t1")),
                ("subject", json!("s")),
            ]),
            entry("claim", vec![
                ("id", json!("c1")),
                ("text", json!("t2")),
                ("subject", json!("s")),
            ]),
   
