# Burn execution exec-b1a24f5d7148

- ts: 2026-10-08T20:58:06Z
- lane: nvidia
- task_id: task-26d644739218
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for chained in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 113fbbd5d7d0552a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17436
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b1a24f5d7148"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b1a24f5d7148.txt

## Output excerpt

#[cfg(test)]
mod tests_chained {
    use super::*;
    use serde_json::{Map, Value, json};

    #[test]
    fn chained_sets_schema_prev_hash_and_hash() {
        let entries = chained(vec![
            rec("claim", "c1", json!({"text": "t"})),
        ]);
        assert_eq!(entries.len(), 1);
        let e = &entries[0];
        assert_eq!(e.get("schema"), Some(&json!(1)));
        assert_eq!(e.get("prev_hash"), Some(&json!(crate::GENESIS)));
        assert!(e.contains_key("hash"));
    }

    #[test]
    fn chained_hash_chain_consistency() {
        let mut entries = vec![
            rec("claim", "c1", json!({"text": "t"})),
            rec("assertion", "x", json!({"claim_id": "c1"})),
        ];
        let chained = chained(entries);
        let mut prev = crate::GENESIS.to_string();
        for e in &chained {
            let stored_hash = e.get("hash").and_then(|v| v.as_str()).expect("hash missing");
            let mut e_copy = e.clone();
            e_copy.remove("hash");
            let computed = crate::canon::hash_record(&Value::Object(e_copy)).expect("hash record failed");
            assert_eq!(stored_hash, &computed, "hash mismatch");
            assert_eq!(e.get("prev_hash").and_then(|v| v.as_str()).unwrap(), &prev);
            prev = stored_hash.to_string();
        }
    }

    #[test]
    fn chained_preserves_order_and_count() {
        let input = vec![
            rec("claim", "c1", json!({"a": 1})),
            rec("assertion", "x", json!({"b": 2})),
            rec("verification", "y", json!({"c": 3})),
        ];
        let output = chained(input.clone());
        assert_eq!(output.len(), input.len());
        for (in_rec, out_rec) in input.iter().zip(output.iter()) {
            for (k, v) in in_rec {
                assert_eq!(out_rec.get(k), Some(v));
            }
        }
    }

    #[test]
    fn chained_then_create_fails_on_unknown_claim() {
        let entries = chained(vec![rec("claim", "c1", json!({"text": "t"}))]);
        assert!(crate::create(&entries, "nope").is_err());
    }

    #[test]
    fn chained_then_verify_bundle_detects_tampered_record() {
        let mut entries = chained(vec![rec("claim", "c1", json!({"text
