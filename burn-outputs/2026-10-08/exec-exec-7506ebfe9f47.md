# Burn execution exec-7506ebfe9f47

- ts: 2026-10-08T21:14:36Z
- lane: nvidia
- task_id: task-d0175dcbd5f2
- kind: testgen_rs (round 17)
- objective: generate 6 unit tests for chained in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 701c0dec1313efbe
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25988
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7506ebfe9f47"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7506ebfe9f47.txt

## Output excerpt

#[cfg(test)]
mod tests_chained {
    use super::*;
    use serde_json::json;
    use crate::bundle::{GENESIS, create, verify_bundle};
    use crate::canon::hash_record;

    #[test]
    fn chained_empty() {
        let out = chained(vec![]);
        assert!(out.is_empty());
    }

    #[test]
    fn chained_single_sets_fields() {
        let mut entries = vec![rec("claim", "c1", json!({"text": "t"}))];
        let out = chained(entries);
        assert_eq!(out.len(), 1);
        let e = &out[0];
        assert_eq!(e.get("schema"), Some(&json!(1)));
        assert_eq!(e.get("prev_hash"), Some(&json!(GENESIS)));
        let hash = e.get("hash").and_then(|v| v.as_str()).expect("hash present");
        assert!(!hash.is_empty());
    }

    #[test]
    fn chained_chain_consistency() {
        let entries = vec![
            rec("claim", "c1", json!({"a": 1})),
            rec("assertion", "x", json!({"b": 2})),
            rec("verification", "y", json!({"c": 3})),
        ];
        let out = chained(entries);
        assert_eq!(out.len(), 3);
        let mut prev = GENESIS.to_string();
        for e in &out {
            let prev_hash = e.get("prev_hash").and_then(|v| v.as_str()).expect("prev_hash");
            assert_eq!(prev_hash, prev);
            let hash = e.get("hash").and_then(|v| v.as_str()).expect("hash");
            prev = hash.to_string();
        }
    }

    #[test]
    fn chained_overwrites_existing_hash() {
        let mut entries = vec![rec("claim", "c1", json!({"text": "t"}))];
        if let Some(e) = entries.get_mut(0) {
            e.insert("hash".into(), json!("tampered"));
        }
        let out = chained(entries);
        let hash = out[0].get("hash").and_then(|v| v.as_str()).expect("hash");
        assert_ne!(hash, "tampered");
        let expected = crate::canon::hash_record(&Value::Object(out[0].clone())).unwrap();
        assert_eq!(hash, expected);
    }

    #[test]
    fn chained_handles_large_input() {
        let entries = (0..10_000)
            .map(|i| rec("claim", format!("c{i}"), json!({"idx": i})))
            .collect();
        let out = chained(entries);
        assert_eq!(out.len(), 10_000);
    }

    #[test]
    fn chained_resists_hostile_input_mutation() {
        let original = vec![rec("claim", "c1", json!({"text": "t"}))];
        let out = chained(original.clone());
        // Mutate the caller's vector after the call
        if let Some(e) = original.get_mut(0) {
            e.insert("text".into(), json!("
