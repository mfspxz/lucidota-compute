# Burn execution exec-fa19711647cf

- ts: 2026-10-08T21:01:35Z
- lane: nvidia
- task_id: task-7f57d2dc3125
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for chained in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 72a0486c0cfbea3c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 31045
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fa19711647cf"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fa19711647cf.txt

## Output excerpt

#[cfg(test)]
mod tests_chained {
    use super::*;
    use serde_json::{json, Value, Map};

    #[test]
    fn chained_empty() {
        let entries: Vec<Map<String, Value>> = Vec::new();
        let res = chained(entries);
        assert!(res.is_empty());
    }

    #[test]
    fn chained_single() {
        let mut entries = vec![rec("claim", "c1", json!({"text": "t"}))];
        let res = chained(entries);
        assert_eq!(res.len(), 1);
        let e = &res[0];
        assert_eq!(e.get("schema"), Some(&json!(1)));
        assert_eq!(e.get("prev_hash"), Some(&json!(GENESIS)));
        assert!(e.get("hash").is_some());
    }

    #[test]
    fn chained_multiple_consistent() {
        let entries = chained(vec![
            rec("claim", "c1", json!({"text": "t"})),
            rec("assertion", "a1", json!({"claim_id": "c1"})),
        ]);
        assert_eq!(entries.len(), 2);
        let h0 = entries[0]["hash"].as_str().unwrap();
        let prev1 = entries[1]["prev_hash"].as_str().unwrap();
        assert_eq!(h0, prev1);
        let h1 = entries[1]["hash"].as_str().unwrap();
        assert_ne!(h0, h1);
    }

    #[test]
    fn chained_preserves_length() {
        let input = vec![
            rec("claim", "c1", json!({"text": "t"})),
            rec("assertion", "a1", json!({"claim_id": "c1"})),
            rec("verification", "v1", json!({"claim_id": "c1"})),
        ];
        let len = input.len();
        let out = chained(input);
        assert_eq!(out.len(), len);
    }

    #[test]
    fn chained_schema_always_one() {
        let entries = chained(vec![
            rec("claim", "c1", json!({"text": "t"})),
            rec("assertion", "a1", json!({"claim_id": "c1"})),
        ]);
        for e in entries {
            assert_eq!(e.get("schema"), Some(&json!(1)));
        }
    }

    #[test]
    fn chained_adversarial_overwrites_existing_fields() {
        let mut m1 = Map::new();
        m1.insert("text".into(), json!("t"));
        m1.insert("hash".into(), json!(42));
        m1.insert("prev_hash".into(), json!(vec![1, 2, 3]));
        let mut m2 = Map::new();
        m2.insert("claim_id".into(), json!("c1"));
        m2.insert("hash".into(), json!("old"));
        m2.insert("prev_hash".into(), json!("old"));
        let entries = chained(vec![m1, m2]);
        assert!(entries[0]["hash"].is_string());
        assert!(entries[0]["prev_hash"].is_string());
        assert_eq!(entries[0]["prev_hash"], json!(GENESIS));
        assert!(entries[1]["hash"].is_string());
        assert!(entries[1]["prev_hash"].is_string());
        assert_eq!(entries[1]["prev_hash"], entries[0]["hash"]);
    }
}
