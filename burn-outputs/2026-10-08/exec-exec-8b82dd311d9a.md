# Burn execution exec-8b82dd311d9a

- ts: 2026-10-08T20:35:28Z
- lane: nvidia
- task_id: task-3b1020b8172f
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for chained in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a433212ee2734e45
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23306
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8b82dd311d9a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8b82dd311d9a.txt

## Output excerpt

#[cfg(test)]
mod tests_chained {
    use super::*;
    use serde_json::{Map, Value};
    use crate::canon::hash_record;

    #[test]
    fn chained_empty() {
        let entries: Vec<Map<String, Value>> = Vec::new();
        let out = chained(entries);
        assert!(out.is_empty());
    }

    #[test]
    fn chained_single
