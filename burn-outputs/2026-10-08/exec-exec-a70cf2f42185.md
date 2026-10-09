# Burn execution exec-a70cf2f42185

- ts: 2026-10-08T20:57:06Z
- lane: nvidia
- task_id: task-87fc9e0d8df6
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for hash_stable in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 74b75e41d7c4550e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 62165
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a70cf2f42185"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a70cf2f42185.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_stable {
    use super::*;
    use serde_json::{json, Map};

    #[test]
    fn test_hash_stable_empty_object() {
        let v = json!({});
        assert_eq!(hash_record(&v).unwrap(), hash_record(&v).unwrap());
    }

    #[
