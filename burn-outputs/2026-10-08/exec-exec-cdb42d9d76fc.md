# Burn execution exec-cdb42d9d76fc

- ts: 2026-10-08T20:28:59Z
- lane: nvidia
- task_id: task-6e9889b9a8bc
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for verify_bundle in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 76102c3c354ac3fc
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23799
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-cdb42d9d76fc"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-cdb42d9d76fc.txt

## Output excerpt

#[cfg(test)]
mod tests_verify_bundle {
    use super::*;
    use serde_json::{json, Value, Map};

    fn rec(id: &str) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("schema".to_string(), json!(1));
        m.insert("id".to_string(), json!(id));
        m
    }

    #[test]
    fn happy_single_record() {
        let r = rec("r1");
        let vec = vec![r.clone()];
        let hash = bundle_hash(&vec).expect("hash");
        let b = json!({
            "bundle": BUNDLE_VERSION,
            "claim_id": "c1",
            "records": vec![r],
            "bundle_hash": hash,
            "claim_status": json!({ "implemented": false, "deployed": false, "proven": false, "overall": "unknown" })
        });
        assert!(verify_bundle(&b).is_ok());
    }

    #[test]
    fn happy_multiple_records() {
        let r1 = rec("r1");
        let r2 = rec("r2");
        let vec = vec![r1.clone(), r2.clone()];
        let hash = bundle_hash(&vec).expect("hash");
        let b = json!({
            "bundle": BUNDLE_VERSION,
            "claim_id": "c2",
            "records": vec![r1, r2],
            "bundle_hash": hash,
            "claim_status": json!({ "implemented": true, "deployed": false, "proven": true, "overall": "implemented" })
        });
        assert!(verify_bundle(&b).is_ok());
    }

    #[test]
    fn happy_empty_records() {
        let vec: Vec<Map<String, Value>> = vec![];
        let hash = bundle_hash(&vec).expect("hash");
        let b = json!({
            "bundle": BUNDLE_VERSION,
            "claim_id": "c3",
            "records": vec![],
            "bundle_hash": hash,
            "claim_status": json!({ "implemented": false, "deployed": false, "proven": false, "overall": "unknown" })
        });
        assert!(verify_bundle(&b).is_ok());
    }

    #[test]
    fn err_missing_field() {
        let b = json!({ "bundle": BUNDLE_VERSION, "claim_id": "x", "records": [] });
        assert!(verify_bundle(&b).is_err());
    }

    #[test]
    fn err_wrong_version() {
        let b = json!({
            "bundle": "0.0.0",
            "claim_id": "x",
            "records": vec![],
            "bundle_hash": "",
            "claim_status": json!({})
        });
        assert!(verify_bundle(&b).is_err());
    }

    #[test]
    fn adversarial_deep_nesting() {
        let mut deep = json!({});
        let mut cur = &mut deep;
        for _ in 0..1000 {
            *cur = json!({ "a": cur });
        }
        let b = json!({
            "bundle": BUNDLE_VERSION,
            "claim_id": "x",
            "records": vec![deep.as_object().unwrap().clone()],
            "bundle_hash": "",
            "claim_status": json!({})
        });
        assert!(verify_bundle(&b).is_err());
    }
}
