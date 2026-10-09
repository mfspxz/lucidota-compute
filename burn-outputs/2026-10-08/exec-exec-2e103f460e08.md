# Burn execution exec-2e103f460e08

- ts: 2026-10-08T21:03:06Z
- lane: nvidia
- task_id: task-03b6ba9a4810
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for hash_record in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8e3db5e442bb32d4
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 114577
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2e103f460e08"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2e103f460e08.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn hash_simple_object() {
        let v = json!({ "a": 1, "b": 2 });
        let h = hash_record(&v).expect("hash ok");
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn hash_empty_object() {
        let v = json!({});
        let h = hash_record(&v).expect("hash ok");
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn hash_deterministic() {
        let v1 = json!({ "z": 1, "a": { "y": 2, "b": 3 } });
        let v2 = json!({ "a": { "b": 3, "y": 
