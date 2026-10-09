# Burn execution exec-a5e7357a5f28

- ts: 2026-10-08T20:39:48Z
- lane: nvidia
- task_id: task-299ba80524f0
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for run_timeout in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 478c5ccb2662f0ed
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19707
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a5e7357a5f28"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a5e7357a5f28.txt

## Output excerpt

#[cfg(test)]
mod tests_run_timeout {
    use super::*;
    use std::process::Command;
    use std::time::Duration;

    #[test]
    fn test_run_timeout_success() {
        let mut cmd = Command::new("true");
        let out = run_timeout(cmd, Duration::from_secs(1)).expect("should succeed");
        assert!(out.status.success());
    }

    #[test]
    fn test_run_timeout_success_with_output() {
        let mut cmd = Command::new("echo");
        cmd.arg("hello");
        let out = run_timeout(cmd, Duration::from_secs(1)).expect("should succeed");
        assert_eq!(String::from_utf8_lossy(&out.stdout).trim(), "hello");
    }

    #[test]
    fn test_run_timeout_boundary() {
        // sleep 0.01s (10ms) and timeout 15ms -> success
        let mut cmd = Command::new("sleep");
        cmd.arg("0.01");
        let out = run_timeout(cmd, Duration::from_millis(15)).expect("should succeed");
        assert!(out.status.success());

        // same command but timeout 5ms -> timeout
        let mut cmd2 = Command::new("sleep");
        cmd2.arg("0.01");
        let err = run_timeout(cmd2, Duration::from_millis(5)).expect_err("should timeout");
        assert_eq!(err, "timeout");
    }

    #[test]
    fn test_run_timeout_spawn_error() {
        let mut cmd = Command::new("this_command_definitely_does_not_exist_12345");
        let err = run_timeout(cmd, Duration::from_secs(1)).expect_err("should fail to spawn");
        assert_eq!(err, "spawn");
    }

    #[test]
    fn test_run_timeout_timeout_kills_child() {
        // sleep 5 seconds, timeout 100ms -> should timeout and kill
        let mut cmd = Command::new("sleep");
        cmd.arg("5");
        let err = run_timeout(cmd, Duration::from_millis(100)).expect_err("should timeout");
        assert_eq!(err, "timeout");
    }

    #[test]
    #[cfg(unix)]
    fn test_run_timeout_adversarial_zero_timeout_and_infinite_sleep() {
        // zero timeout, command that sleeps indefinitely (sleep infinity)
        let mut cmd = Command::new("sleep");
        cmd.arg("infinity");
        let err = run_timeout(cmd, Duration::from_secs(0)).expect_err("should timeout immediately");
        assert_eq!(err, "timeout");
    }
}
