# Burn execution exec-e0e6a0d2601f

- ts: 2026-10-08T20:54:53Z
- lane: nvidia
- task_id: task-c1caa3f9f859
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for chained in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5a796ccba636d44b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23220
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e0e6a0d2601f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e0e6a0d2601f.txt

## Output excerpt

#[cfg(test)]
mod tests_chained {
    use super::*;
    use serde_json::{json, Value};

    #[test]
    fn chained_empty() {
        let out = chained(vec![]);
        assert!(out.is_empty());
    }

    #[test]
    fn chained_single() {
        let mut input = vec![rec("claim", "c1", json!({"text": "t"}))];
        let out = chained(input);
        assert_eq!(out.len(), 1);
        let e = &out[0];
        assert_eq!(e.get("schema"), Some(&json!(1)));
        assert_eq!(e.get("prev_hash"), Some(&json!(super::GENESIS)));
        let mut expected = e.clone();
        expected.remove("hash");
        let h = crate::canon::hash_record(&Value::Object(expected)).unwrap();
        assert_eq!(e.get("hash"), Some(&json!(h)));
    }

    #[test]
    fn chained_th
