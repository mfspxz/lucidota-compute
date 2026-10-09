# Burn execution exec-18ca531bfd0e

- ts: 2026-10-08T20:16:08Z
- lane: nvidia
- task_id: task-54e65e4c23e7
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for run_timeout in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 60b2471ac4a22621
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28484
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-18ca531bfd0e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-18ca531bfd0e.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_run_timeout {
    use super::*;
    use std::process::Command;
    use std::time::Duration;

    #[test]
    fn run_timeout_success() {
        let mut cmd = Command::new("true");
        let out = run_timeout(cmd, Duration::from_secs(1)).expect("command should succeed");
        assert!(out.status.success());
    }

    #[test]
    fn run_timeout_failure() {
        let mut cmd = Command::new("false");
        let out = run_timeout(cmd, Duration::from_secs(1)).expect("command should run");
        assert!(!out.status.success());
    }

    #[test]
    fn run_timeout_boundary_exact() {
        // sleep for 50 ms, timeout 50 ms
        let mut cmd = Command::new("sh");
        cmd.arg("-c").arg("sleep 0.05");
        let out = run_timeout(cmd, Duration::from_millis(50)).expect("should finish just in time");
        assert!(out.status.success());
    }

    #[test]
    fn run_timeout_spawn_error() {
        let mut cmd = Command::new("this_binary_does_not_exist_12345");
        let err = run_timeout(cmd, Duration::from_millis(10)).err().expect("should fail to spawn");
        assert_eq!(err, "spawn");
    }

    #[test]
    fn run_timeout_timeout() {
        let mut cmd = Command::new("sh");
        cmd.arg("-c").arg("sleep 0.2");
        let err = run_timeout(cmd, Duration::from_millis(50)).err().expect("should timeout");
        assert_eq!(err, "timeout
