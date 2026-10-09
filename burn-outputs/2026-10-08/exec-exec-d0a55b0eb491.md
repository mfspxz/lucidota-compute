# Burn execution exec-d0a55b0eb491

- ts: 2026-10-08T20:52:34Z
- lane: nvidia
- task_id: task-2a99449a52b4
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for fold in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 72f93e008ad53e14
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22918
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d0a55b0eb491"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d0a55b0eb491.txt

## Output excerpt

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
    fn fold_happy_path_simple_claim() {
        let entries = vec![
            entry("claim", &[("id".into(), json!("c1")), ("text".into(), json!("hello")), ("subject".into(), json!("s1"))]),
            entry("assertion", &[("claim_id".into(), json!("c1")), ("state".into(), json!("dim1"))]),
            entry("verification", &[("claim_id".into(), json!("c1")), ("state".into(), json!("dim1")), ("result".into(), json!("pass"))]),
        ];
        let res = fold(&entries).expect("fold should succeed");
        let claim = res.get("c1").expect("claim c1 present");
        assert_eq!(claim.text, "hello");
        assert_eq!(claim.dims.get("dim1"), Some(&DimState::Asserted));
    }

    #[test]
    fn fold_boundary_duplicate_claim_same_text_errors() {
        let entries = vec![
            entry("claim", &[("id".into(), json!("dup")), ("text".into(), json!("same")), ("subject".into(), json!("x"))]),
            entry("claim", &[("id".into(), json!("dup")), ("text".into(), json!("same")), ("subject".into(), json!("y"))]),
        ];
        let err = fold(&entries).expect_err("duplicate claim should error");
        assert!(err.contains("duplicate claim identity"));
    }

    #[test]
    fn fold_boundary_assertion_on_unknown_claim_errors() {
        let entries = vec![entry(
            "assertion",
            &[("claim_id".into(), json!("missing")), ("state".into(), json!("dim1"))],
        )];
        let err = fold(&entries).expect_err("orphan assertion should error");
        assert!(err.contains("orphan assertion"));
    }

    #[test]
    fn fold_error_invalid_dimension_in_assertion() {
        let entries = vec![entry(
            "assertion",
            &[("claim_id".into(), json!("c1")), ("state".into(), json!("bogus_dim"))],
        )];
        let err = fold(&entries).expect_err("invalid dimension should error");
        assert!(err.contains("invalid dimension"));
    }

    #[test]
    fn fold_error_invalid_dimension_in_verification() {
        let entries = vec![entry(
            "verification",
            &[("claim_id".into(), json!("c1")), ("state".into(), json!("bad")), ("result".into(), json!("fail"))],
        )];
        let err = fold(&entries).expect_err("invalid dimension should error");
        assert!(err.contains("invalid dimension"));
    }

    #[test]
    fn fold_adversarial_missing_fields_and_extra_noise() {
        // Missing required fields, extra unknown keys, non‑string values where strings expected
        let entries = vec![
            entry(
                "claim",
                &[
                    ("id".into(), json!(42)), // not a string -> 
