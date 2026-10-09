# Burn execution exec-4c9db911d4bf

- ts: 2026-10-08T20:12:25Z
- lane: nvidia
- task_id: task-86b61a24b110
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for fold in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b14e4f1172b2ebda
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11744
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4c9db911d4bf"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4c9db911d4bf.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_fold {
    use super::*;
    use serde_json::{json, Map, Value};

    fn entry(kind: &str, fields: &[(&str, Value)]) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("kind".to_string(), json!(kind));
        for (k, v) in fields {
            m.insert(k.to_string(), v.clone());
        }
        m
    }

    #[test]
    fn fold_happy_single_claim_with_assertion_and_verification() {
        let ents = vec![
            entry(
                "claim",
                &[
                    ("id", json!("c1")),
                    ("text", json!("The sky is blue")),
                    ("subject", json!("sky")),
                ],
            ),
            entry(
                "assertion",
                &[("claim_id", json!("c1")), ("state", json!("color"))],
            ),
            entry(
                "verification",
                &[
                    ("claim_id", json!("c1")),
                    ("state", json!("color")),
                    ("result", json!("true")),
                ],
            ),
        ];

        let res = fold(&ents).expect("fold should succeed");
        let claim = res.get("c1").expect("claim c1 present");
        // subject cloned into String
        assert_eq!(claim.subject.as_ref(), "sky");
        assert_eq!(claim.text, "The sky is blue");
        // dimension color should be Verified after successful verification
        assert_eq!(claim.dims.get("color"), Some(&DimState::Verified));
        // other dimensions remain Unknown
        for d in DIMS.iter().filter(|&&dim| dim != "color") {
            assert_eq!(claim.dims.get(*d), Some(&DimState::Unknown));
        }
    }

    #[test]
    fn fold_boundary_duplicate_claim_id_errors() {
        let ents = vec![
            entry(
                "claim",
                &[("id", json!("dup")), ("text", json!("first"))],
            ),
            entry(
                "claim",
                &[("id", json!("dup")), ("text", json!("second"))],
            ),
        ];
        let err = fold(&ents).expect_err("duplicate claim should error");
        assert!(err.contains("duplicate claim identity"));
        assert!(err.contains("line 2"));
    }

    #[test]
    fn fold_boundary_assertion_for_unknown_claim_errors() {
        let ents = vec![entry(
            "assertion",
            &[("claim_id", json!("missing")), ("state", json!("source"))],
        )];
        let err = fold(&ents).expect_err("orphan assertion should error");
        assert!(err.contains("orphan assertion for unknown claim"));
        assert!(err.contains("line 1"));
    }

    #[test]
    fn fold_error_invalid_dimension_in_assertion() {
        let ents = vec![
            entry(
                "claim",
                &[("id", json!("c1")), ("text", json!("t"))],
            ),
            entry(
                "assertion",
                &[("claim_id", json!("c1")), ("state", json!("not_a_dim"))],
            ),
       
