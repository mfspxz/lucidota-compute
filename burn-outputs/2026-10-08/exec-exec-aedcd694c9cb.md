# Burn execution exec-aedcd694c9cb

- ts: 2026-10-08T20:49:33Z
- lane: nvidia
- task_id: task-4586d2faca88
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for run_timeout in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 435ab0192ebb6962
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23028
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-aedcd694c9cb"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-aedcd694c9cb.txt

## Output excerpt

#[cfg(test)]
mod tests_run_timeout {
    use super::run_timeout;
    use std::process::{Command, Stdio};
    use std::time::Duration;

    #[test]
    fn test_success_echo() {
        let mut cmd = Command::new("echo");
        cmd.arg("hello");
        let out = run_timeout(cmd, Duration::from_secs(1)).expect("should succeed");
        assert_eq!(out.status.code(), Some(0));
        assert!(String::from_utf8_lossy(&out.stdout).contains("hello"));
    }

    #[test]
    fn test_success_true() {
        let mut cmd = Command::new("true");
        let out = run_timeout(cmd, Duration::from_millis(10)).expect("should succeed");
        assert_eq!(out.status.code(), Some(0));
        assert!(out.stdout.is_empty());
        assert!(out.stderr.is_empty());
    }

    #[test]
    fn test_boundary_timeout_just_enough() {
        let mut cmd = Command::new("true");
        let out = run_timeout(cmd, Duration::from_millis(0)).expect("should succeed");
        assert_eq!(out.status.code(), Some(0));
    }

    #[test]
    fn test_error_spawn() {
        let mut cmd = Command::new("this_binary_definitely_does_not_exist_12345");
        let err = run_timeout(cmd, Duration::from_secs(1)).expect_err("should fail");
        assert_eq!(err, "spawn");
    }

    #[test]
    fn test_error_timeout() {
        #[cfg(unix)]
        {
            let mut cmd = Command::new("sleep");
            cmd.arg("2");
            let err = run_timeout(cmd, Duration::from_millis(200)).expect_err("should timeout");
            assert_eq!(err, "timeout");
        }
        #[cfg(windows)]
        {
            let mut cmd = Command::new("cmd");
            cmd.args(&["/C", "timeout", "/t", "2", ">nul"]);
            let err = run_timeout(cmd, Duration::from_millis(200)).expect_err("should timeout");
            assert_eq!(err, "timeout");
        }
    }

    #[test]
    fn test_adversarial_null_args() {
        let mut cmd = Command::new("true");
        cmd.stdin(Stdio::null()).stdout(Stdio::null()).stderr(Stdio::null());
        let out = run_timeout(cmd, Duration::from_millis(10)).expect("should succeed");
        assert_eq!(out.status.code(), Some(0));
    }
}
