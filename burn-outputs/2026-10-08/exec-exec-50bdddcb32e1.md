# Burn execution exec-50bdddcb32e1

- ts: 2026-10-08T20:30:26Z
- lane: nvidia
- task_id: task-17252987058d
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for run_timeout in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: aae0de18811f1f0f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 39700
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-50bdddcb32e1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-50bdddcb32e1.txt

## Output excerpt

#[cfg(test)]
mod tests_run_timeout {
    use super::*;
    use std::time::Duration;
    use std::process::Command;

    #[test]
    fn test_success_quick() {
        let mut cmd = Command::new("sh");
        cmd.arg("-c").arg
