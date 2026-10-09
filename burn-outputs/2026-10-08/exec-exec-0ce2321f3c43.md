# Burn execution exec-0ce2321f3c43

- ts: 2026-10-08T21:14:51Z
- lane: nvidia
- task_id: task-e42f26330180
- kind: testgen_rs (round 17)
- objective: generate 6 unit tests for read_key in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9f2f8d73332a0558
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24484
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0ce2321f3c43"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0ce2321f3c43.txt

## Output excerpt

#[cfg(test)]
mod tests_read_key {
    use super::*;
    use std::env;
    use tempfile::Temp
