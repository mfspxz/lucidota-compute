# Burn execution exec-bf31dba5d893

- ts: 2026-10-08T21:08:36Z
- lane: nvidia
- task_id: task-40015ea6ea74
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for libc_fsync in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6bbb9de9b6533659
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22047
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-bf31dba5d893"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-bf31dba5d893.txt

## Output excerpt

#[cfg(test)]
mod tests_libc_fsync {
    use super::libc_fsync;
    use std::env;
    use std::fs::{self, File, OpenOptions};
    use std::io::Write;
    use std::os::unix::io::AsRawFd;
    use std::process;

    fn temp_file() -> (File, std::path::PathBuf) {
        let dir = env::temp_dir();
        let path = dir.join(format!("test_libc_fsync_{}", process::id()));
        let file = OpenOptions::new()
            .create(true)
            .write(true)
            .truncate(true)
            .open(&path)
            .expect("failed to create temp file");
        (file, path)
    }

    #[test]
    fn test_libc_fsync_success() {
        let (file, path) = temp_file();
        writeln!(file, "some data").expect("write failed");
        file.flush().expect("flush failed");
        let fd = file.as_raw_fd();
        let res = unsafe { libc_fsync(fd) };
        assert_eq!(0, res, "fsync should succeed on valid fd");
        drop(file);
        let _ = fs::remove_file(path);
    }

    #[test]
    fn test_libc_fsync_boundary_stdin() {
        // fd 0 refers to stdin; fsync should succeed (or at least not return -EBADF)
        let res = unsafe { libc_fsync(0) };
        assert!(res == 0 || res == -1, "unexpected fsync result on stdin");
        if res == -1 {
            // On some platforms stdin may not be seekable; accept error.
            let err = std::io::Error::last_os_error();
            assert_eq!(err.raw_os_error(), Some(libc::EBADF) ||
                       err.raw_os_error() == Some(libc::EINVAL),
                       "unexpected error on stdin fsync");
        }
    }

    #[test]
    fn test_libc_fsync_boundary_invalid_fd() {
        let res = unsafe { libc_fsync(-1) };
        assert_eq!(res, -1, "fsync on invalid fd should return -1");
        let err = std::io::Error::last_os_error();
        assert_eq!(err.raw_os_error(), Some(libc::EBADF),
                   "expected EBADF for fd -1");
    }

    #[test]
    fn test_libc_fsync_error_closed_fd() {
        let (file, path) = temp_file();
        let fd = file.as_raw_fd();
        drop(file); // close the fd
        // Immediately use the fd before it may be reused.
        let res = unsafe { libc_fsync(fd) };
        assert_eq!(res, -1, "fsync on closed fd should return -1");
        let err = std::io::Error::last_os_error();
        assert_eq!(err.raw_os_error(), Some(libc::EBADF),
                   "expected EBADF for closed fd");
        let _ = fs::remove_file(path);
    }

    #[test]
    fn test_libc_fsync_error_negative_large_fd() {
        let res = unsafe { libc_fsync(-2) };
        assert_eq!(res, -1, "fsync on negative fd should return -1");
        let err = std::io::Error::last_os_error();
        assert_eq!(err.raw_os_error(), Some(libc::EBADF),
                   "expected EBADF for fd -2");
    }

    #[test]
    #[should_panic] // Demonstrates hostile caller passing out‑of‑range fd; we expect panic from assert.
    fn test_libc_fsync_adversarial_max_fd() {
    
