# Burn execution exec-8390847df2bb

- ts: 2026-10-08T20:33:32Z
- lane: nvidia
- task_id: task-c2d0d0a30a70
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for run_timeout in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f65e848d7640ee94
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 31558
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8390847df2bb"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8390847df2bb.txt

## Output excerpt

#[cfg(test)]
mod tests_run_timeout {
    use super::*;
    use std::process::Command;
    use std::time::Duration;

    #[test]
    fn test_success_quick() {
        let mut cmd = Command::new("true");
        let out = run_timeout(cmd, Duration::from_secs(1)).expect("should succeed");
        assert!(out.status.success());
    }

    #[test]
    fn test_success_with_output() {
        let mut cmd = Command::new("echo");
        cmd.arg("hello");
        let out = run_timeout(cmd, Duration::from_secs(1)).expect("should succeed");
        assert_eq!(String::from_utf8_lossy(&out.stdout).trim(), "hello");
    }

    #[test]
    fn test_boundary_zero_timeout() {
        // a command that does nothing; zero timeout should still allow it to finish instantly
        let mut cmd = Command::new("true");
        let out = run_timeout(cmd, Duration::from_secs(0)).expect("should succeed");
        assert!(out.status.success());
    }

    #[test]
    fn test_error_spawn() {
        let mut cmd = Command::new("this_binary_does_not_exist_98765");
        let err = run_timeout(cmd, Duration::from_millis(100)).err().expect("should err");
        assert_eq!(err, "spawn");
    }

    #[test]
    fn test_error_timeout() {
        let mut cmd = Command::new("sleep");
        cmd.arg("2");
        let err = run_timeout(cmd, Duration::from_millis(50)).err().expect("should
