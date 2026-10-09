# Burn execution exec-9f17d22ec5f6

- ts: 2026-10-08T21:01:35Z
- lane: nvidia
- task_id: task-a45b0b1395e0
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for verify_bundle in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: daa070e411c6c16a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 33231
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9f17d22ec5f6"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9f17d22ec5f6.txt

## Output excerpt

#[cfg(test)]
mod tests_verify_bundle {
    use super::*;
    use crate::ledger::GENESIS;
    use serde_json::json;

    /// Helper to create a record map with schema=1 and optional fields.
    fn rec(id: &str, prev: Option<String>, extra: serde_json::Map<String, serde_json::Value>) -> serde_json::Map<String, serde_json::Value> {
        let mut m = serde_json::Map::new();
        m.insert("schema".to_string(), json!(1));
        m.insert("id".to_string(), json!(id));
        if let Some(p) = prev {
            m.insert("prev".to_string(), json!(p));
        }
        for (k, v) in extra {
            m.insert(k, v);
        }
        m
    }

    /// Build a bundle Value from parts.
    fn bundle(
        claim_id: &str,
        records: Vec<serde_json::Map<String, serde_json::Value>>,
        bundle_hash: String,
        claim_status: serde_json::Value,
    ) -> serde_json::Value {
        let mut m = serde_json::Map::new();
        m.insert("bundle".to_string(), json!(BUNDLE_VERSION));
        m.insert("claim_id".to_string(), json!(claim_id));
        m.insert("records".to_string(), json!(records));
        m.insert("bundle_hash".to_string(), json!(bundle_hash));
        m.insert("claim_status".to_string(), json!(claim_status));
        json!(m)
    }

    #[test]
    fn test_happy_path_minimal() {
        // Single record that chains from GENESIS.
        let r = rec(
            "rec1",
            Some(GENESIS.id.clone()),
            serde_json::Map::new(),
        );
        let records = vec![r];
        let recomputed_hash = bundle_hash(&records.iter().map(|r| json!(r)).collect::<Vec<_>>())
            .expect("bundle_hash should succeed");
        // Assume fold returns a claim with all dims true and overall "implemented".
        let claim_status = json!({
            "implemented": true,
            "deployed": true,
            "proven": true,
            "overall": "implemented"
        });
        let bnd = bundle("claim_a", records, recomputed_hash, claim_status);
        let verdict = verify_bundle(&bnd).expect("valid bundle");
        assert_eq!(verdict.claim_id, "claim_a");
        assert_eq!(verdict.record_count, 1);
        assert_eq!(verdict.overall, "implemented");
    }

    #[test]
    fn test_happy_path_two_records()
