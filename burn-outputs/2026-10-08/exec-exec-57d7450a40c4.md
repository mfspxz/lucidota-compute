# Burn execution exec-57d7450a40c4

- ts: 2026-10-08T21:11:15Z
- lane: nvidia
- task_id: task-9b6b95514177
- kind: testgen_rs (round 16)
- objective: generate 6 unit tests for chained in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1ed42b9e21401e6d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19882
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-57d7450a40c4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-57d7450a40c4.txt

## Output excerpt

#[cfg(test)]
mod tests_chained {
    use super::*;
    use crate::canon::GENESIS;
    use serde_json::{Map, Value};

    #[test]
    fn chained_first_prev_hash_is_genesis() {
        let entries = chained(vec![rec("claim", "c1", json!({}))]);
        assert_eq!(entries[0]["prev_hash"], json!(GENESIS));
    }

    #[test]
    fn chained_hash_chain_consistency() {
        let mut entries = vec![
            rec("claim", "c1", json!({"a": 1})),
            rec("assertion", "x", json!({"b": 2})),
        ];
        let chained = chained(entries);
        let mut prev = GENESIS.to_string();
        for e in &chained {
            let expected_hash = crate::canon::hash_record(&Value::Object(e.clone())).unwrap();
            assert_eq!(e["hash"], json!(expected_hash));
            assert_eq!(e["prev_hash"], json!(prev));
            prev = expected_hash;
        }
    }

    #[test]
    fn chained_empty_input_returns_empty() {
        let entries = chained(Vec::<Map<String, Value>>::new());
        assert!(entries.is_empty());
    }

    #[test]
    fn chained_handles_entries_with_existing_hash_field() {
        let mut e = rec("claim", "c1", json!({}));
        e.insert("hash".into(), json!("preexisting"));
        let mut entries = chained(vec![e]);
        let expected_hash = crate::canon::hash_record(&Value::Object(entries[0].clone())).unwrap();
        assert_eq!(entries[0]["hash"], json!(expected_hash));
        assert_ne!(entries[0]["hash"], json!("preexisting"));
    }

    #[test]
    fn chained_large_vec_does_not_panic() {
        let entries = (0..10_000usize)
            .map(|i| rec("claim", &format!("c{}", i), json!({"idx": i})))
            .collect();
        let chained = chained(entries);
        assert_eq!(chained.len(), 10_000);
        assert_eq!(chained[0]["prev_hash"], json!(GENESIS));
        assert!(chained.last().unwrap().contains_key("hash"));
    }

    #[test]
    fn chained_resists_hostile_mutation_of_input_after_call() {
        let mut entries = vec![rec("claim", "c1", json!({})), rec("assertion", "x", json!({}))];
        let chained_result = chained(entries.clone());
        if let Some(e) = entries.get_mut(0) {
            e.insert("prev_hash".into(), json!("tampered"));
        }
        assert_eq!(chained_result[0]["prev_hash"], json!(GENESIS));
        let mut prev = GENESIS.to_string();
        for e in &chained_result {
            let expected_hash = crate::canon::hash_record(&Value::Object(e.clone())).unwrap();
            assert_eq!(e["hash"], json!(expected_hash));
            assert_eq!(e["prev_hash"], json!(prev));
            prev = expected_hash;
        }
    }
}
