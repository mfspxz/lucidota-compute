# Burn execution exec-297a0362d78b

- ts: 2026-10-08T20:37:48Z
- lane: nvidia
- task_id: task-ab320ebdcdf4
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for run_timeout in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ded427ae8d9df193
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 93590
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-297a0362d78b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-297a0362d78b.txt

## Output excerpt

#[cfg(test)]
mod tests_run_timeout {
    use super::*;
    use std::process::Command;
    use std::time::Duration;
    use std::thread;

    #[test]
    fn run_timeout_echo_success() {
        let mut cmd = Command::new("echo");
        cmd.arg("hello");
        let out = run_timeout(cmd, Duration::from_secs(1)).expect("should succeed");
        assert_eq!(out.status.code(), Some(0));
        assert_eq!(String::from_utf8_lossy(&out.stdout).trim(), "hello");
    }

    #[test]
    fn run_timeout_stderr_capture() {
        let mut cmd = Command::new("sh");
        cmd.arg("-c").arg("echo error >&2");
        let out = run_timeout(cmd, Duration::from_secs(1)).expect("should succeed");
        assert_eq!(out.status.code(), Some(0));
        assert!(out.stdout.is_empty());
        assert_eq!(String::from_utf8_lossy(&out.stderr).trim(), "error");
    }

    #[test]
    fn run_timeout_boundary_sleep_short() {
        let mut cmd = Command::new("sh");
        cmd.arg("-c").arg("sleep 0.005"); // 5ms
        let out = run_timeout(cmd, Duration::from_millis(10)).expect("should succeed");
        assert_eq!(out.status.code(), Some(0));
    }

    #[test]
    fn run_timeout_spawn_failure() {
        let mut cmd = Command::new("this_binary_does_not_exist_12345");
        let err = run_timeout(cmd, Duration::from_secs(1)).expect_err("should fail");
        assert_eq!(err, "spawn");
    }

    #[test]
    fn run_timeout_exceeds_timeout() {
        let mut cmd = Command::new("sh");
        cmd.arg("-c").arg("sleep 0.05"); // 50ms
        let err = run_timeout(cmd, Duration::from_millis(10)).expect_err("should timeout");
        assert_eq!(err, "timeout");
    }

    #[test]
    fn run_timeout_zero_timeout_is_adversarial() {
        let mut cmd = Command::new("true"); // instant success
        let err = run_timeout(cmd, Duration::from_zero).expect_err("should timeout instantly");
        assert_eq!(err, "timeout");
    }
}
