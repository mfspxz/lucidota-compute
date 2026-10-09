# Burn execution exec-0a8d9f139b33

- ts: 2026-10-08T20:32:44Z
- lane: nvidia
- task_id: task-65f1448577a5
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for libc_fsync in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5f90b18f0d8eb869
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18229
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0a8d9f139b33"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0a8d9f139b33.txt

## Output excerpt

#[cfg(test)]
mod tests_libc_fsync {
    use super::libc_fsync;
    use std::fs::{self, File};
    use std::io::Write;
    use std::os::unix::io::AsRawFd;

    #[cfg(unix)]
    #[test]
    fn happy_path_fsync_on_regular_file() {
        let tmp_dir = std::env::temp_dir();
        let file_path = tmp_dir.join(format!("test_fsync_{}.dat", std::process::id()));
        let mut f = File::create(&file_path).unwrap();
        writeln!(f, "some data").unwrap();
        let fd = f.as_raw_fd();
        let ret = unsafe { libc_fsync(fd) };
        assert_eq!(ret, 0, "fsync should succeed on a valid file");
        drop(f);
        let _ = fs::remove_file(file_path);
    }

    #[cfg(unix)]
    #[test]
    fn happy_path_fsync_on_zero_length_file() {
        let tmp_dir = std::env::temp_dir();
        let file_path = tmp_dir.join(format!("test_fsync_zero_{}.dat", std::process::id()));
        let f = File::create(&file_path).unwrap();
        let fd = f.as_raw_fd();
        let ret = unsafe { libc_fsync(fd) };
        assert_eq!(ret, 0, "fsync should succeed on an empty file");
        drop(f);
        let _ = fs::remove_file(file_path);
    }

    #[cfg(unix)]
    #[test]
    fn happy_path_fsync_on_read_only_file() {
        let tmp_dir = std::env::temp_dir();
        let file_path = tmp_dir.join(format!("test_fsync_ro_{}.dat", std::process::id()));
        {
            let mut f = File::create(&file_path).unwrap();
            writeln!(f, "readonly").unwrap();
        }
        let f = File::open(&file_path).unwrap();
        let fd = f.as_raw_fd();
        let ret = unsafe { libc_fsync(fd) };
        assert_eq!(ret, 0, "fsync should succeed on a read‑only file");
        drop(f);
        let _ = fs::remove_file(file_path);
    }

    #[cfg(unix)]
    #[test]
    fn error_path_invalid_fd_negative() {
        let ret = unsafe { libc_fsync(-1) };
        assert_eq!(ret, -1, "fsync should fail with -1 for negative fd");
    }

    #[cfg(unix)]
    #[test]
    fn error_path_closed_fd() {
        let tmp_dir = std::env::temp_dir();
        let file_path = tmp_dir.join(format!("test_fsync_closed_{}.dat", std::process::id()));
        let f = File::create(&file_path).unwrap();
        let fd = f.as_raw_fd();
        drop(f); // close the file
        let ret = unsafe { libc_fsync(fd) };
        assert_eq!(ret, -1, "fsync should fail on a closed fd");
        let _ = fs::remove_file(file_path);
    }

    #[cfg(unix)]
    #[test]
    fn adversarial_fd_stdin() {
        // fd 0 is typically stdin; fsync on a pipe/terminal should fail
        let ret = unsafe { libc_fsync(0) };
        assert_eq!(ret, -1, "fsync on stdin should fail");
    }
}
