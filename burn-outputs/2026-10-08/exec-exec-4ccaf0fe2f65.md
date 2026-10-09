# Burn execution exec-4ccaf0fe2f65

- ts: 2026-10-08T20:51:43Z
- lane: nvidia
- task_id: task-cfc64af76c6b
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for chained in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a9786a06d8260cdc
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27575
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4ccaf0fe2f65"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4ccaf0fe2f65.txt

## Output excerpt

#[cfg(test)]
mod tests_chained {
    use super::*;
    use serde_json::{json, Map, Value};

    fn rec(ty:
