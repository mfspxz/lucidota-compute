# Burn execution exec-afed05ecb0e7

- ts: 2026-10-08T21:01:28Z
- lane: nvidia
- task_id: task-2721b3496c53
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for source_id in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ff75acecafe8c20d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 33227
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-afed05ecb0e7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-afed05ecb0e7.txt

## Output excerpt

#[cfg(test)]
mod tests_source_id {
    use super::source_id;
    use std::panic;

    const H: &str = env!("GIT_HASH");

    #[
