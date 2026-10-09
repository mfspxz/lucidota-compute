# Burn execution exec-2e2c5a7fc945

- ts: 2026-10-08T20:41:59Z
- lane: nvidia
- task_id: task-12f0146a08a8
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for chained in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 319272ec39d9b6d3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24973
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2e2c5a7fc945"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2e2c5a7fc945.txt

## Output excerpt

#[cfg(test)]
mod tests_chained {
    use super::*;
    use crate::canon::hash_record;
    use serde_json::Value;
    use std::collections::HashMap;

    type Map = HashMap<String, Value>;

    #[test]
    fn chained_empty() {
        let entries = chained(vec![]);
        assert!(entries.is_empty());
    }

    #[test]
    fn chained_single_fields() {
        let mut entries = vec![rec("claim", "c1", json!({"text": "t"}))];
        let chained = chained(entries);
        assert_eq!(chained.len(), 1);
        let e = &chained[0];
        assert_eq!(e.get("schema"), Some(&json!(1)));
        assert_eq!(e.get("prev_hash"), Some(&json!(crate::GENESIS)));
        let hash_val = e.get("hash").expect("hash missing");
        let computed = hash_record(&Value::Object(e.clone())).expect("hash record");
        assert_eq!(hash_val, &json!(computed));
    }

    #[test]
    fn chained_three_links() {
        let entries = chained(vec![
            rec("claim", "c1", json!({"text": "t"})),
            rec("assertion", "x", json!({"claim_id": "c1"})),
            rec("verification", "y", json!({"claim_id": "c1"})),
        ]);
        assert_eq!(entries.len(), 3);
        assert_eq!(entries[0]["prev_hash"], json!(crate::GENESIS));
        assert_eq!(entries[1]["prev_hash"], entries[0]["hash"]);
        assert_eq!(entries[2]["prev_hash"], entries[1]["hash"]);
        for e in &entries {
            let computed = hash_record(&Value::Object(e.clone())).expect("hash record");
            assert_eq!(e["hash"], json!(computed));
        }
    }

    #[test]
    fn chained_preserves_length() {
        let input = vec![
            rec("claim", "c1", json!({"a": 1})),
            rec("assertion", "x", json!({"b": 2})),
            rec("verification", "y", json!({"c": 3})),
            rec("claim", "c2", json!({"d": 4})),
        ];
        let out = chained(input);
        assert_eq!(out.len(), 4);
    }

    #[test]
    fn chained_adversarial_hostile_forgery() {
        let mut entries = vec![
            rec("claim", "c1", json!({"text": "t"})),
            rec("assertion", "x", json!({"claim_id": "c1"})),
        ];
        let mut chained = chained(entries);
        let forged_hash = "000000000000000000000000000000000000000000000000000000000000dead".to_string();
        chained[0]["hash"] = json!(forged_hash.clone());
        chained[1]["prev_hash"] = json!(forged_hash
