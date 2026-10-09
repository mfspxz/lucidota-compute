# Burn execution exec-f54e05b2850c

- ts: 2026-10-08T20:23:47Z
- lane: nvidia
- task_id: task-12b0f4d5d0d7
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for run_timeout in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e6ae6c97b2868a8e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27608
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f54e05b2850c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f54e05b2850c.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_run_timeout {
    use super::*;
    use std::process::Command;
    use std::time::Duration;

    #[test]
    fn run_timeout_success() {
        let mut cmd = Command::new("echo");
        cmd.arg("hello");
        let out = run_timeout(cmd, Duration::from_secs(5)).expect("command should succeed");
        assert_eq!(out.stdout, b"hello\n");
    }

    #[test]
    fn run_timeout_boundary_short() {
        let mut cmd = Command::new("true");
        let out = run_timeout(cmd, Duration::from_millis(1)).expect("should succeed");
        assert!(out.status.success());
    }

    #[test]
    fn run_timeout_boundary_exact() {
        #[cfg(unix)]
        {
            let mut cmd = Command::new("sh");
            cmd.arg("-c").arg("sleep 0.01");
            let out = run_timeout(cmd, Duration::from_millis(10)).expect("should succeed");
            assert!(out.status.success());
        }
        #[cfg(not(unix))]
        {
            let mut cmd = Command::new("cmd");
            cmd.arg("/C").arg("timeout /t 0 >nul");
            let out = run_timeout(cmd, Duration::from_millis(50)).expect("should succeed");
            assert!(out.status.success());
        }
    }

    #[test]
    fn run_timeout_spawn_error() {
        let mut cmd = Command::new("nonexistent_command_xyz987");
        let err = run_timeout(cmd, Duration::from_secs(1)).expect_err("should fail to spawn");
        assert_eq
