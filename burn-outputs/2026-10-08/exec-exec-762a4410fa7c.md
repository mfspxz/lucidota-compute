# Burn execution exec-762a4410fa7c

- ts: 2026-10-08T20:38:38Z
- lane: nvidia
- task_id: task-75d196b6375d
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for create in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b94b5cd358cc1dd4
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22526
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-762a4410fa7c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-762a4410fa7c.txt

## Output excerpt

#[cfg(test)]
mod tests_create {
    use super::*;
    use serde_json::{json, Map, Value};

    fn entry(id: &str, claim_id: &str, hash: &str) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("id".into(), json!(id));
        m.insert("claim_id".into(), json!(claim_id));
        m.insert("hash".into(), json!(hash));
        m
    }

    #[test]
    fn happy_path_single_record() {
        let claim_id = "c1";
        let entries = vec![entry("e1", claim_id, ledger::GENESIS)];
        let bundle = create(&entries, claim_id).expect("should succeed");
        assert_eq!(bundle["claim_id"], json!(claim_id));
        assert_eq!(bundle["record_count"], json!(1_i64));
        assert_eq!(bundle["head_hash"], json!(ledger::GENESIS));
    }

    #[test]
    fn happy_path_multiple_records_claim_middle() {
        let claim_id = "c_mid";
        let entries = vec![
            entry("e0", "other", ledger::GENESIS),
            entry("e1", claim_id, "hash1"),
            entry("e2", "other", "hash2"),
        ];
        let bundle = create(&entries, claim_id).expect("should succeed");
        assert_eq!(bundle["claim_id"], json!(claim_id));
        assert_eq!(bundle["record_count"], json!(3_i64));
        // head_hash should be hash of last matching record (e1)
        assert_eq!(bundle["head_hash"], json!("hash1"));
    }

    #[test]
    fn happy_path_claim_last_record_boundary() {
        let claim_id = "c_last";
        let entries = vec![
            entry("e0", "other", ledger::GENESIS),
            entry("e1", claim_id, "final_hash"),
        ];
        let bundle = create(&entries, claim_id).expect("should succeed");
        assert_eq!(bundle["record_count"], json!(2_i64));
        assert_eq!(bundle["head_hash"], json!("final_hash"));
    }

    #[test]
    #[should_panic(expected = "unknown claim")]
    fn error_path_unknown_claim() {
        let claim_id = "missing";
        let entries = vec![entry("e0", "other", ledger::GENESIS)];
        create(&entries, claim_id).expect_err("should fail");
    }

    #[test]
    #[should_panic(expected = "has no records")]
    fn error_path_claim_no_records() {
        let claim_id = "ghost";
        let entries = vec![entry("e0", "different", ledger::GENESIS)];
        create(&entries, claim_id).expect_err("should fail");
    }

    #[test]
    fn adversarial_malformed_hash_type() {
        // Provide a hash that is not a string; bundle_hash expects strings,
        // causing an Err from create.
        let claim_id = "bad_hash";
        let mut m = Map::new();
        m.insert("id".into(), json!(claim_id));
        m.insert("claim_id".into(), json!(claim_id));
        m.insert("hash".into(), json!(123)); // non‑string hash
        let entries = vec![m];
        let res = create(&entries, claim_id);
        assert!(res.is_err(), "expected error due to non‑string hash");
    }
}
