# Burn execution exec-5871dab967c1

- ts: 2026-10-08T20:42:14Z
- lane: nvidia
- task_id: task-5792cfbc9613
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for read_key in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: bd5b933d69bb3942
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24427
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5871dab967c1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5871dab967c1.txt

## Output excerpt

#[cfg(test)]
mod tests_read_key {
    use super::*;
    use std::fs;

    fn setup_key(content: &str) {
        let path = sig_key
