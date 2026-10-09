# Burn execution exec-dee42b40da57

- ts: 2026-10-08T20:46:23Z
- lane: nvidia
- task_id: task-f6efb3cf9583
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for run_timeout in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d08c615cf7843b95
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26946
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-dee42b40da57"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-dee42b40da57.txt

## Output excerpt

#[cfg(test)]
mod tests_run_timeout {
    use super::run_timeout;
    use std::process::{Command, Stdio};
    use std::time::Duration;

    #[test]
    fn test_successful_command() {
        let mut cmd = Command::new("echo");
        cmd.arg("hello");
        let out = run_timeout(cmd, Duration::from_secs(2)).expect("command should succeed");
        assert_eq!(String::from_utf8_lossy(&out.stdout), "hello\n");
        assert_eq!(out.status.success(), true);
    }

    #[test]
    fn test_failing_command_returns_output() {
        let mut cmd = Command::new("false");
        let out = run_timeout(cmd, Duration::from_secs(2)).expect("command should run");
        assert!(!out.status.success());
        // stderr may be empty; just ensure we got an Output
        assert_eq!(out.stdout.len(), 0);
    }

    #[test]
    fn test_output_capture() {
        let mut cmd = Command::new("sh");
        cmd.arg("-c").arg("echo out >&2; echo err >&1");
        let out = run_timeout(cmd, Duration::from_secs(2)).expect("command should run");
        let stdout = String::from_utf8_lossy(&out.stdout);
        let stderr = String::from_utf8_lossy(&out.stderr);
        assert_eq!(stdout.trim(), "err");
        assert_eq!(stderr.trim(), "out");
    }

    #[test]
    fn test_spawn_error() {
        let mut cmd = Command::new("this_command_does_not_exist_12345");
        let err = run_timeout(cmd, Duration::from_secs(2)).expect_err("should fail to spawn");
        assert_eq!(err, "spawn");
    }

    #[test]
    fn test_timeout_exceeded() {
        let mut cmd = Command::new("cat");
        cmd.stdin(Stdio::piped()); // child will block waiting for stdin
        let err = run_timeout(cmd, Duration::from_millis(100)).expect_err("should timeout");
        assert_eq!(err, "timeout");
    }

    #[test]
    fn test_adversarial_stdin_block_hostile_caller() {
        // Caller provides a command that reads from stdin but never closes it,
        // forcing our timeout logic to kill the child.
        let mut cmd = Command::new("cat");
        cmd.stdin(Stdio::piped());
        // Do not write anything or close stdin; child blocks.
        let err = run_timeout(cmd, Duration::from_millis(50)).expect_err("hostile input should cause timeout");
        assert_eq!(err, "timeout");

