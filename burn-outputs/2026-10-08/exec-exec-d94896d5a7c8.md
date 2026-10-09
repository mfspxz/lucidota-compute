# Burn execution exec-d94896d5a7c8

- ts: 2026-10-08T21:08:08Z
- lane: nvidia
- task_id: task-08979ede9f37
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for chained in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 20a6b121f886d3c7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25937
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d94896d5a7c8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d94896d5a7c8.txt

## Output excerpt

#[cfg(test)]
mod tests_chained {
    use super::*;
    use serde_json::{Map, Value, json};

    #[test]
    fn chained_empty() {
        let entries: Vec<Map<String, Value>> = Vec::new();
        let result = chained(entries);
        assert!(result.is_empty());
    }

    #[test]
    fn chained_single_entry_sets_fields() {
        let entry = rec("claim", "c1", json!({"text": "t"}));
        let mut result = chained(vec![entry]);
        assert_eq!(result.len(), 1);
        let e = &result[0];
        assert_eq!(e.get("schema"), Some(&json!(1)));
        assert_eq!(e.get("prev_hash"), Some(&json!(crate::GENESIS)));
        let hash = e.get("hash").expect("hash present");
        assert!(hash.is_string());
    }

    #[test]
    fn chained_chain_correctness() {
        let e1 = rec("claim", "c1", json!({"a": 1}));
        let e2 = rec("assertion", "x", json!({"b": 2}));
        let e3 = rec("verification", "y", json!({"c": 3}));
        let mut result = chained(vec![e1, e2, e3]);
        assert_eq!(result.len(), 3);
        assert_eq!(result[0]["prev_hash"], json!(crate::GENESIS));
        let h0 = crate::canon::hash_record(&Value::Object(result[0].clone())).expect("hash");
        assert_eq!(result[1]["prev_hash"], json!(h0));
        let h1 = crate::canon::hash_record(&Value::Object(result[1].clone())).expect("hash");
        assert_eq!(result[2]["prev_hash"], json!(h1));
        for e in &result {
            assert_eq!(e["schema"], json!(1));
        }
    }

    #[test]
    fn chained_then_tamper_detected() {
        let entries = chained(vec![rec("claim", "c1", json!({"text": "t", "subject": "s"}))]);
        let mut b = create(&entries, "c1").expect("bundle creation");
        // tamper with a field inside the first record
        b["records"][0]["text"] = json!("tampered");
        assert!(verify_bundle(&b).is_err());
    }

    #[test]
    fn chained_then_status_l
