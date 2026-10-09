# Burn execution exec-19c9d5ad36f9

- ts: 2026-10-08T20:52:48Z
- lane: nvidia
- task_id: task-2c049aed8543
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for run_timeout in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8d937f684d1c8d35
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22956
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-19c9d5ad36f9"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-19c9d5ad36f9.txt

## Output excerpt

#[cfg(test)]
mod tests_run_timeout {
    use super::run_timeout;
    use std::process::Command;
    use std::time::Duration;

    #[test]
    fn happy_path_success() {
        let mut cmd = Command::new("true");
        let out = run_timeout(cmd, Duration::from_secs(1)).expect("should succeed");
        assert!(out.status.success());
    }

    #[test]
    fn happy_path_failure_nonzero_exit() {
        let mut cmd = Command::new("false");
        let out = run_timeout(cmd, Duration::from_secs(1)).expect("should succeed");
        assert!(!out.status.success());
    }

    #[test]
    fn boundary_timeout_just_exceeded() {
        #[cfg(unix)]
        {
            let mut cmd = Command::new("sh");
            cmd.arg("-c").arg("sleep 2");
            let res = run_timeout(cmd, Duration::from_millis(1500));
            assert_eq!(res, Err("timeout"));
        }
        #[cfg(not(unix))]
        {
            let mut cmd = Command::new("cmd");
            cmd.arg("/C").arg("timeout /t 2 >nul");
            let res = run_timeout(cmd, Duration::from_millis(1500));
            assert_eq!(res, Err("timeout"));
        }
    }

    #[test]
    fn error_path_spawn_fail() {
        let mut cmd = Command::new("this_binary_does_not_exist_12345");
        let err = run_timeout(cmd, Duration::from_secs(1)).unwrap_err();
        assert_eq!(err, "spawn");
    }

    #[test]
    fn error_path_timeout_zero() {
        let mut cmd = Command::new("true");
        let err = run_timeout(cmd, Duration::from_secs(0)).unwrap_err();
        assert_eq!(err, "timeout");
    }

    #[test]
    fn adversarial_malformed_input() {
        let mut cmd = Command::new("");
        let err = run_timeout(cmd, Duration::from_secs(1)).unwrap_err();
        assert_eq!(err, "spawn");
    }
}
