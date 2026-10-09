# Burn execution exec-e113b7b3fee6

- ts: 2026-10-08T20:20:22Z
- lane: nvidia
- task_id: task-d29f3403c81e
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for run_timeout in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 82a18fd87de02dc8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15687
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e113b7b3fee6"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e113b7b3fee6.txt

## Output excerpt

#[cfg(test)]
mod tests_run_timeout {
    use super::*;
    use std::time::Duration;

    #[test]
    fn test_run_timeout_success_quick() {
        let mut cmd = std::process::Command::new("true");
        let out = run_timeout(cmd, Duration::from_secs(5)).expect("should succeed");
        assert!(out.status.success());
    }

    #[test]
    fn test_run_timeout_boundary_exact() {
        let mut cmd = std::process::Command::new("sh");
        cmd.arg("-c").arg("sleep 0.1");
        let out = run_timeout(cmd, Duration::from_millis(100)).expect("should succeed");
        assert!(out.status.success());
    }

    #[test]
    fn test_run_timeout_output_capture() {
        let mut cmd = std::process::Command::new("echo");
        cmd.arg("hello");
        let out = run_timeout(cmd, Duration::from_secs(1)).expect("should succeed");
        let stdout = String::from_utf8_lossy(&out.stdout);
        assert_eq!(stdout.trim(), "hello");
    }

    #[test]
    fn test_run_timeout_spawn_error() {
        let mut cmd = std::process::Command::new("this_command_does_not_exist_12345");
        let err = run_timeout(cmd, Duration::from_secs(1)).expect_err("should fail");
        assert_eq!(err, "spawn");
    }

    #[test]
    fn test_run_timeout_wait_error_path() {
        let mut cmd = std::process::Command::new("sleep");
        cmd.arg("10");
        let err = run_timeout(cmd, Duration::from_millis(10)).expect_err("should timeout");
        assert_eq!(err, "timeout");
    }

    #[test]
    fn test_run_timeout_adversarial_zero_timeout() {
        let mut cmd = std::process::Command::new("true");
        match run_timeout(cmd, Duration::from_secs(0)) {
            Err("timeout") => {}
            Ok(_) => panic!("expected timeout"),
            Err(e) => panic!("unexpected error: {}", e),
        }
    }
}
