# Burn execution exec-6236dd42c9c3

- ts: 2026-10-08T20:32:18Z
- lane: nvidia
- task_id: task-6656c0862618
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for verify_bundle in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: fa9549bd25e78b22
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 29771
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6236dd42c9c3"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6236dd42c9c3.txt

## Output excerpt

#[cfg(test)]
mod tests_verify_bundle {
    use super::*;
    use crate::ledger::GENESIS;
    use serde_json::{json, Value, Map};

    fn make_record(schema: i64, extra: Map<String, Value>) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("schema".to_string(), json!(schema));
        for (k, v) in extra {
            m.insert(k, v);
        }
        m
    }

    fn build_valid_bundle() -> Value {
        let claim_id = "test-claim".to_string();
        let rec1 = make_record(1, {
            let mut m = Map::new();
            m.insert("id".to_string(), json!("rec1"));
            m
        });
        let rec2 = make_record(1, {
            let mut m = Map::new();
            m.insert("id".to_string(), json!("rec2"));
            m
        });
        let records = vec![rec1, rec2];
        let records_val = json!(records);
        let bundle_hash_val = bundle_hash(&records_val
