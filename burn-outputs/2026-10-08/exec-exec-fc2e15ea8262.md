# Burn execution exec-fc2e15ea8262

- ts: 2026-10-08T21:09:13Z
- lane: nvidia
- task_id: task-b402fca2fad5
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for run_timeout in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ebe9b75e1fa74a33
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22951
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fc2e15ea8262"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fc2e15ea8262.txt

## Output excerpt

#[cfg(test)]
mod tests_run_timeout {
    use super::*;
    use std::process::Command;
    use std::time::Duration;

    #[test]
    fn run_timeout_success_true() {
        let mut cmd = Command::new("true");
        let out = run_timeout(cmd, Duration::from_secs(5)).expect("should succeed");
        assert!(out.status.success());
    }

    #[test]
    fn run_timeout_success_echo() {
        let mut cmd = Command::new("echo");
        cmd.arg("hello");
        let out = run_timeout(cmd, Duration::from_secs(2)).expect("should succeed");
        let stdout = String::from_utf8_lossy(&out.stdout);
        assert_eq!(stdout.trim(), "hello");
    }

    #[test]
    fn run_timeout_boundary_sleep() {
        let mut cmd = Command::new("sh");
        cmd.arg("-c").arg("sleep 0.1");
        let out = run_timeout(cmd, Duration::from_millis(150)).expect("should succeed");
        assert!(out.status.success());
    }

    #[test]
    fn run_timeout_error_spawn() {
        let mut cmd = Command::new("this_binary_definitely_does_not_exist_12345");
        let err = run_timeout(cmd, Duration::from_secs(1)).expect_err("should fail");
        assert_eq!(err, "spawn");
    }

    #[test]
    fn run_timeout_error_timeout() {
        let mut cmd = Command::new("sh");
        cmd.arg("-c").arg("sleep 2");
        let err = run_timeout(cmd, Duration::from_millis(100)).expect_err("should timeout");
        assert_eq!(err, "timeout");
    }

    #[test]
    fn run_timeout_adversarial_zero_timeout() {
        let mut cmd = Command::new("sh");
        cmd.arg("-c").arg("sleep 1");
        let res = run_timeout(cmd, Duration::from_secs(0));
        assert_eq!(res, Err("timeout"));
    }
}
