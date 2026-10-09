# Burn execution exec-c97aa8c39b2d

- ts: 2026-10-08T21:18:55Z
- lane: nvidia
- task_id: task-1ff4ecef8d7b
- kind: testgen_rs (round 18)
- objective: generate 6 unit tests for run_timeout in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 83d92c4bc301f3ab
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16923
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c97aa8c39b2d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c97aa8c39b2d.txt

## Output excerpt

#[cfg(test)]
mod tests_run_timeout {
    use super::run_timeout;
    use std::process::Command;
    use std::time::{Duration, Instant};

    #[test]
    fn happy_path_success_quick() {
        let mut cmd = Command::new("echo");
        cmd.arg("hello");
        let out = run_timeout(cmd, Duration::from_secs(5)).expect("command should succeed");
        assert_eq!(String::from_utf8_lossy(&out.stdout).trim(), "hello");
        assert!(out.stderr.is_empty());
    }

    #[test]
    fn happy_path_boundary_just_under_timeout() {
        let start = Instant::now();
        let mut cmd = Command::new("sh");
        cmd.arg("-c").arg("sleep 0.015"); // 15 ms
        let out = run_timeout(cmd, Duration::from_millis(20)).expect("should finish before timeout");
        let elapsed = start.elapsed();
        assert!(elapsed < Duration::from_millis(20));
        assert_eq!(out.status.code(), Some(0));
    }

    #[test]
    fn happy_path_boundary_exact_timeout() {
        let start = Instant::now();
        let mut cmd = Command::new("sh");
        cmd.arg("-c").arg("sleep 0"); // immediate
        let out = run_timeout(cmd, Duration::from_millis(0)).expect("should succeed with zero timeout");
        assert_eq!(out.status.code(), Some(0));
        let elapsed = start.elapsed();
        assert!(elapsed < Duration::from_millis(5)); // should be near instant
    }

    #[test]
    fn error_path_spawn_failure() {
        let mut cmd = Command::new("this_binary_definitely_does_not_exist_12345");
        let err = run_timeout(cmd, Duration::from_secs(1)).expect_err("should fail to spawn");
        assert_eq!(err, "spawn");
    }

    #[test]
    fn error_path_timeout() {
        let mut cmd = Command::new("sh");
        cmd.arg("-c").arg("sleep 2"); // longer than timeout
        let err = run_timeout(cmd, Duration::from_millis(50)).expect_err("should timeout");
        assert_eq!(err, "timeout");
    }

    #[test]
    fn adversarial_test_overrides_io() {
        // Caller pre‑sets stdout/stderr to something; run_timeout should still pipe them.
        let mut cmd = Command::new("echo");
        cmd.arg("test");
        // Intentionally set to inherited (or any) before call – function overrides.
        cmd.stdout(std::process::Stdio::inherit());
        cmd.stderr(std::process::Stdio::inherit());
        let out = run_timeout(cmd, Duration::from_secs(1)).expect("should succeed");
        assert_eq!(String::from_utf8_lossy(&out.stdout).trim(), "test");
        assert!(out.stderr.is_empty());
    }
}
