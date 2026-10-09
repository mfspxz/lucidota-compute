# Burn execution exec-342ecb4c089d

- ts: 2026-10-08T20:12:42Z
- lane: nvidia
- task_id: task-bace24959378
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for run_timeout in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4223b9091d8d3a8b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15759
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-342ecb4c089d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-342ecb4c089d.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_run_timeout {
    use super::*;
    use std::process::Command;
    use std::time::Duration;

    #[test]
    fn test_success_quick() {
        let mut cmd = Command::new("echo");
        cmd.arg("hello");
        let out = run_timeout(cmd, Duration::from_secs(1)).expect("command should succeed");
        assert_eq!(out.stdout, b"hello\n");
        assert!(out.status.success());
    }

    #[test]
    fn test_success_within_timeout() {
        #[cfg(unix)]
        {
            let mut cmd = Command::new("sleep");
            cmd.arg("0.05"); // 50 ms
            let out = run_timeout(cmd, Duration::from_millis(200)).expect("should succeed");
            assert!(out.status.success());
        }
        #[cfg(windows)]
        {
            let mut cmd = Command::new("timeout");
            cmd.arg("/t").arg("1"); // 1 second
            let out = run_timeout(cmd, Duration::from_secs(2)).expect("should succeed");
            assert!(out.status.success());
        }
    }

    #[test]
    fn test_timeout_exceeded() {
        #[cfg(unix)]
        {
            let mut cmd = Command::new("sleep");
            cmd.arg("2"); // 2 seconds
            let err = run_timeout(cmd, Duration::from_millis(100)).expect_err("should timeout");
            assert_eq!(err, "timeout");
        }
        #[cfg(windows)]
        {
            let mut cmd = Command::new("timeout");
            cmd.arg("/t").arg("5"); // 5 seconds
            let err = run_timeout(cmd, Duration::from_millis(100)).expect_err("should timeout");
            assert_eq!(err, "timeout");
        }
    }

    #[test]
    fn test_spawn_failure() {
        let mut cmd = Command::new("this_binary_does_not_exist_12345");
        let err = run_timeout(cmd, Duration::from_secs(1)).expect_err("spawn should fail");
        assert_eq!(err, "spawn");
    }

    #[test]
    fn test_zero_timeout() {
        #[cfg(unix)]
        {
            let mut cmd = Command::new("sleep");
            cmd.arg("1"); // will take longer than zero timeout
            let err = run_timeout(cmd, Duration::from_secs(0)).expect_err("zero timeout should trigger timeout");
            assert_eq!(err, "timeout");
        }
        #[cfg(windows)]
        {
            let mut cmd = Command::new("timeout");
            cmd.arg("/t").arg("1");
            let err = run_timeout(cmd, Duration::from_secs(0)).expect_err("zero timeout should trigger timeout");
            assert_eq!(err, "timeout");
        }
    }

    #[test]
    fn test_adversarial_large_args() {
        // Supply a very large argument list; the function should not panic.
        let big_arg: String = std::iter::repeat('x').take(100_000).collect();
        let mut cmd = Command::new("echo");
        cmd.arg(big_arg);
        let out = run_timeout(cmd, Duration::from_secs(2)).expect("command should succeed despite large args");
        // Echo will output the argument plus a newline; we just check that we got something.
        assert!
