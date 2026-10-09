# Burn execution exec-ab017ed547be

- ts: 2026-10-08T20:19:51Z
- lane: nvidia
- task_id: task-e30d25e21101
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for libc_fsync in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2f8074923ca17e7a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18539
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ab017ed547be"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ab017ed547be.txt

## Output excerpt

#[cfg(test)]
mod tests_libc_fsync {
    use super::libc_fsync;
    use std::fs::{File, OpenOptions};
    use std::io::{self, Write};
    use std::os::unix::io::AsRawFd;
    use std::temp::NamedTempFile;

    #[test]
    fn test_libc_fsync_on_valid_file() {
        let mut temp = NamedTempFile::new().expect("create temp file");
        writeln!(temp, "test data").expect("write");
        let fd = temp.as_file().as_raw_fd();
        let res = unsafe { libc_fsync(fd) };
        assert_eq!(res, 0, "fsync should succeed on a valid file descriptor");
    }

    #[test]
    fn test_libc_fsync_on_readonly_file() {
        let mut temp = NamedTempFile::new().expect("create temp file");
        writeln!(temp, "readonly").expect("write");
        let file = File::open(temp.path()).expect("open for read");
        let fd = file.as_raw_fd();
        let res = unsafe { libc_fsync(fd) };
        assert_eq!(res, 0, "fsync should succeed on a read‑only file descriptor");
    }

    #[test]
    fn test_libc_fsync_on_empty_file() {
        let mut temp = NamedTempFile::new().expect("create temp file");
        // no data written
        let fd = temp.as_file().as_raw_fd();
        let res = unsafe { libc_fsync(fd) };
        assert_eq!(res, 0, "fsync should succeed on an empty file descriptor");
    }

    #[test]
    fn test_libc_fsync_on_invalid_fd_returns_error() {
        let res = unsafe { libc_fsync(-1) };
        assert_eq!(res, -1, "fsync on an invalid fd should return -1");
        let err = io::Error::last_os_error();
        assert!(err.raw_os_error().is_some(), "setting errno expected for invalid fd");
    }

    #[test]
    fn test_libc_fsync_on_closed_fd() {
        let mut temp = NamedTempFile::new().expect("create temp file");
        writeln!(temp, "data").expect("write");
        let fd = temp.as_file().as_raw_fd();
        drop(temp); // close the file
        let res = unsafe { libc_fsync(fd) };
        assert_eq!(res, -1, "fsync on a closed fd should return -1");
        let err = io::Error::last_os_error();
        assert!(err.raw_os_error().is_some(), "setting errno expected for closed fd");
    }

    #[test]
    fn test_libc_fsync_adversarial_large_fd() {
        let large_fd: i32 = 1_000_000; // unlikely to be a valid descriptor
        let res = unsafe { libc_fsync(large_fd) };
        assert_eq!(res, -1, "fsync on an implausibly large fd should fail");
        let err = io::Error::last_os_error();
        assert!(err.raw_os_error().is_some(), "setting errno expected for large fd");
    }
}
