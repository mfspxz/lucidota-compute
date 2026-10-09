# Burn execution exec-c9526fd2f5ae

- ts: 2026-10-08T20:49:01Z
- lane: nvidia
- task_id: task-53e8b2c80aff
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for libc_fsync in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 65202fc9d2d51232
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25019
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c9526fd2f5ae"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c9526fd2f5ae.txt

## Output excerpt

#[cfg(test)]
mod tests_libc_fsync {
    use super::*;
    use std::fs::File;
    use std::io::Write;
    use std::env;
    use std::process;
    use std::os::unix::io::AsRawFd;

    #[test]
    fn test_libc_fsync_success_regular_file() {
        let dir = env::temp_dir();
        let path = dir.join(format!("test_libc_fsync_reg_{}.tmp", process::id()));
        let mut file = File::create(&path).expect("create");
        file.write_all(b"some data for fsync test").expect("write");
        let fd = file.as_raw_fd();
        let res = super::libc_fsync(fd);
        assert_eq!(res, 0, "fsync should succeed on a regular file");
        let _ = std::fs::remove_file(path);
    }

    #[test]
    fn test_libc_fsync_success_zero_length() {
        let dir = env::temp_dir();
        let path = dir.join(format!("test_libc_fsync_zero_{}.tmp", process::id()));
        let mut file = File::create(&path).expect("create");
        // no write, zero-length file
        let fd = file.as_raw_fd();
        let res = super::libc_fsync(fd);
        assert_eq!(res, 0, "fsync should succeed on a zero-length file");
        let _ = std::fs::remove_file(path);
    }

    #[test]
    fn test_libc_fsync_success_large_file() {
        let dir = env::temp_dir();
        let path = dir.join(format!("test_libc_fsync_large_{}.tmp", process::id()));
        let mut file = File::create(&path).expect("create");
        const SIZE: usize = 64 * 1024; // 64 KiB
        let data = vec![0u8; SIZE];
        file.write_all(&data).expect("write large buffer");
        let fd = file.as_raw_fd();
        let res = super::libc_fsync(fd);
        assert_eq!(res, 0, "fsync should succeed on a larger file");
        let _ = std::fs::remove_file(path);
    }

    #[test]
    fn test_libc_fsync_error_invalid_fd() {
        let res = super::libc_fsync(-1);
        assert_eq!(res, -1, "fsync should fail with an invalid fd");
    }

    #[test]
    fn test_libc_fsync_error_pipe_fd() {
        let stdin = std::io::stdin();
        let fd = stdin.as_raw_fd();
        let res = super::libc_fsync(fd);
        assert_eq!(res, -1, "fsync should fail on a pipe (stdin)");
    }

    #[test]
    fn test_libc_fsync_adversarial_closed_fd() {
        let dir =
