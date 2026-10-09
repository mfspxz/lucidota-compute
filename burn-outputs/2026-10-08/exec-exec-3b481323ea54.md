# Burn execution exec-3b481323ea54

- ts: 2026-10-08T20:55:58Z
- lane: nvidia
- task_id: task-12152dd8c05b
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for run_timeout in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d7a580dc5f060337
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17821
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3b481323ea54"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3b481323ea54.txt

## Output excerpt

#[cfg(test)]
mod tests_run_timeout {
    use super::*;
    use std::process::Command;
    use std::time::Duration;
    use std::thread;
    use std::time::Instant;

    #[test]
    fn run_timeout_success() {
        let mut cmd = Command::new("echo");
        cmd.arg("hello");
        let out = run_timeout(cmd, Duration::from_secs(5)).expect("command should run");
        assert_eq!(out.status.code(), Some(0));
        assert_eq!(String::from_utf8_lossy(&out.stdout).trim(), "hello");
    }

    #[test]
    fn run_timeout_failure() {
        let mut cmd = Command::new("false");
        let out = run_timeout(cmd, Duration::from_secs(5)).expect("command should run");
        assert_eq!(out.status.code(), Some(1));
    }

    #[test]
    fn run_timeout_boundary_just_enough() {
        let start = Instant::now();
        let mut cmd = Command::new("sh");
        cmd.arg("-c").arg("sleep 0.09"); // 90 ms
        let out = run_timeout(cmd, Duration::from_millis(100)).expect("should finish before timeout");
        let elapsed = start.elapsed().as_millis() as u64;
        assert!(elapsed < 120); // generous upper bound
        assert_eq!(out.status.code(), Some(0));
    }

    #[test]
    fn run_timeout_boundary_just_insufficient() {
        let mut cmd = Command::new("sh");
        cmd.arg("-c").arg("sleep 0.11"); // 110 ms
        let err = run_timeout(cmd, Duration::from_millis(100)).expect_err("should timeout");
        assert_eq!(err, "timeout");
    }

    #[test]
    fn run_timeout_spawn_error() {
        let mut cmd = Command::new("this_command_definitely_does_not_exist_12345");
        let err = run_timeout(cmd, Duration::from_secs(1)).expect_err("spawn should fail");
        assert_eq!(err, "spawn");
    }

    #[test]
    fn run_timeout_adversarial_zero_timeout() {
        let mut cmd = Command::new("sh");
        cmd.arg("-c").arg("sleep 0.05"); // 50 ms
        let err = run_timeout(cmd, Duration::ZERO).expect_err("zero timeout should trigger timeout");
        assert_eq!(err, "timeout");
    }
}
