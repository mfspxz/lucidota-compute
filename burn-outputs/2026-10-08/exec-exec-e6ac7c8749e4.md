# Burn execution exec-e6ac7c8749e4

- ts: 2026-10-08T20:26:54Z
- lane: nvidia
- task_id: task-5fefd0a683fd
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for run_timeout in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: aad473fdd8d08f78
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21330
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e6ac7c8749e4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e6ac7c8749e4.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_run_timeout {
    use super::{run_timeout, TIMEOUT};
    use std::process::{Command, Stdio, Child};
    use std::sync::{Arc, Mutex};
    use std::thread;
    use std::time::Duration;

    #[test]
    fn test_run_timeout_success() {
        let mut cmd = Command::new("true");
        cmd.stdout(Stdio::piped()).stderr(Stdio::piped());
        let out = run_timeout(cmd, TIMEOUT).expect("command should succeed");
        assert!(out.status.success());
        assert_eq!(out.stdout.len(), 0);
        assert_eq!(out.stderr.len(), 0);
    }

    #[test]
    fn test_run_timeout_failure_nonzero() {
        let mut cmd = Command::new("false");
        cmd.stdout(Stdio::piped()).stderr(Stdio::piped());
        let out = run_timeout(cmd, TIMEOUT).expect("command should run");
        assert!(!out.status.success());
        assert_eq!(out.stdout.len(), 0);
        assert_eq!(out.stderr.len(), 0);
    }

    #[test]
    fn test_run_timeout_boundary_under() {
        // sleep for 90% of TIMEOUT, should finish before timeout
        let dur = TIMEOUT.mul_f64(0.9);
        let mut cmd = Command::new("sh");
        cmd.arg("-c")
            .arg(&format!("sleep {}", dur.as_secs_f64()));
        cmd.stdout(Stdio::piped()).stderr(Stdio::piped());
        let out = run_timeout(cmd, TIMEOUT).expect("should complete");
        assert!(out.status.success());
    }

    #[test]
    fn test_run_timeout_over() {
        // sleep for 150% of TIMEOUT, should be killed
        let dur = TIMEOUT.mul_f64(1.5);
        let mut cmd = Command::new("sh");
        cmd.arg("-c")
            .arg(&format!("sleep {}", dur.as_secs_f64()));
        cmd.stdout(Stdio::piped()).stderr(Stdio::piped());
        let err = run_timeout(cmd, TIMEOUT).expect_err("should timeout");
        assert_eq!(err, "timeout");
    }

    #[test]
    fn test_run_timeout_spawn_error() {
        let mut cmd = Command::new("this_binary_definitely_does_not_exist_12345");
        cmd.stdout(Stdio::piped()).stderr(Stdio::piped());
        let err = run_timeout(cmd, TIMEOUT).expect_err("should fail to spawn");
        assert_eq!(err, "spawn");
    }

    #[test]
    fn test_run_timeout_wait_error() {
        // Create a child, wait on it once, then give the same child to run_timeout.
        // The second wait_with_output will fail, causing run_timeout to return Err("wait").
        let mut cmd = Command::new("true");
        cmd.stdout(Stdio::piped()).stderr(Stdio::piped());
        let mut child = cmd.spawn().expect("spawn");
        // Consume the output so the child is now waited.
        let _ = child.wait_with_output().expect("first wait");
        // Put the already-waited child into the shared state.
        let shared = Arc::new(Mutex::new(Some(child)));
        let worker = Arc::clone(&shared);
        let (tx, rx) = std::sync::mpsc::channel();
        thread::spawn(move || {
            let out = worker.lock().unwrap().take().map(|c| c.wait_with_output());
            let _ 
