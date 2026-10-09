# Burn execution exec-e33a570b5749

- ts: 2026-10-08T20:33:06Z
- lane: nvidia
- task_id: task-1c806bdecefc
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for fold in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7f47cccd9ec95ebe
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19304
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e33a570b5749"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e33a570b5749.txt

## Output excerpt

#[cfg(test)]
mod tests_fold {
    use serde_json::{Map, Value};
    use crate::model::{fold, Claim, DimState, DIMS};

    #[test]
    fn test_fold_empty() {
        let entries: Vec<Map<String, Value>> = vec![];
        let result = fold(&entries).expect("fold should succeed on empty input");
        assert!(result.is_empty());
    }

    #[test]
    fn test_claim_assertion_verification_happy_path() {
        let mut entries = Vec::new();
        entries.push(json!({
            "kind": "claim",
            "id": "c1",
            "text": "The sky is blue",
            "subject": "weather"
        }));
        entries.push(json!({
            "kind": "assertion",
            "claim_id": "c1",
            "state": DIMS[0] // first dimension, e.g., "existence"
        }));
        entries.push(json!({
            "kind": "verification",
            "claim_id": "c1",
            "state": DIMS[0],
            "result": "true"
        }));
        let claims = fold(&entries).expect("fold should succeed");
        let claim = claims.get("c1").expect("claim c1 should exist");
        assert_eq!(claim.text, "The sky is blue");
        assert_eq!(claim.dims[DIMS[0]], DimState::Verified);
    }

    #[test]
    fn test_assertion_idempotent_on_asserted() {
        let mut entries = Vec::new();
        entries.push(json!({
            "kind": "claim",
            "id": "c2",
            "text": "Repeated assertion test",
            "subject": "test"
        }));
        // First assertion: Unknown -> Asserted
        entries.push(json!({
            "kind": "assertion",
            "claim_id": "c2",
            "state": DIMS[1]
        }));
        // Second assertion on same dimension: should be no‑op
        entries.push(json!({
            "kind": "assertion",
            "claim_id": "c2",
            "state": DIMS[1]
        }));
        let claims = fold(&entries).expect("fold should succeed");
        let claim = claims.get("c2").expect("claim c2 should exist");
        assert_eq!(claim.dims[DIMS[1]], DimState::Asserted);
    }

    #[test]
    fn test_duplicate_claim_different_text_error() {
        let mut entries = Vec::new();
        entries.push(json!({
            "kind": "claim",
            "id": "dup",
            "text": "first version",
            "subject": "s"
        }));
        entries.push(json!({
            "kind": "claim",
            "id": "dup",
            "text": "second version",
            "subject": "s"
        }));
        let err = fold(&entries).expect_err("duplicate claim with different text should error");
        assert!(err.contains("line 2: claim dup text changed (immutable)"));
    }

    #[test]
    fn test_orphan_assertion_error() {
        let entries = vec![json!({
            "kind": "assertion",
            "claim_id": "ghost",
            "state": DIMS[0]
        })];
        let err = fold(&entries).expect_err("assertion for unknown claim should error");
        assert!(err.contains("line 1: orphan asserti
