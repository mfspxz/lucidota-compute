# Burn execution exec-f99a7974cdf7

- ts: 2026-10-08T20:23:02Z
- lane: nvidia
- task_id: task-d0c27d2ea305
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for libc_fsync in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5739aee5a629ab18
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16816
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f99a7974cdf7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f99a7974cdf7.txt

## Output excerpt

#[cfg(test)]
mod tests_libc_fsync {
    use super::libc_fsync;
    use std::env;
    use std::fs::{self, File};
    use std::io::Write;
    use std::os::unix::io::{IntoRawFd, FromRawFd};

    fn temp_file() -> (File, std::path::PathBuf) {
        let dir = env::temp_dir();
        let mut path = dir;
        path.push(format!(
            "test_libc_fsync_{}_{}.tmp",
            std::process::id(),
            rand::random::<u64>()
        ));
        let file = File::create(&path).expect("create temp file");
        (file, path)
    }

    #[test]
    fn libc_fsync_success_on_regular_file() {
        let (mut file, path) = temp_file();
        writeln!(file, "data").expect("write");
        let fd = file.into_raw_fd();
        let res = unsafe { libc_fsync(fd) };
        assert_eq!(res, 0, "fsync should succeed on a valid file descriptor");
        // Re‑own the fd to close it properly.
        let _ = unsafe { File::from_raw_fd(fd) };
        fs::remove_file(path).ok();
    }

    #[test]
    fn libc_fsync_success_on_readonly_file() {
        let (mut file, path) = temp_file();
        writeln!(file, "readonly").expect("write");
        let fd = file.into_raw_fd();
        // Downgrade to read‑only by reopening.
        let _ = unsafe { File::from_raw_fd(fd) };
        let ro_file = File::open(&path).expect("open read‑only");
        let fd = ro_file.into_raw_fd();
        let res = unsafe { libc_fsync(fd) };
        assert_eq!(res, 0, "fsync should succeed on a read‑only file descriptor");
        let _ = unsafe { File::from_raw_fd(fd) };
        fs::remove_file(path).ok();
    }

    #[test]
    fn libc_fsync_success_on_zero_length_file() {
        let (mut file, path) = temp_file();
        // file is zero length; no write needed.
        let fd = file.into_raw_fd();
        let res = unsafe { libc_fsync(fd) };
        assert_eq!(res, 0, "fsync should succeed on an empty file");
        let _ = unsafe { File::from_raw_fd(fd) };
        fs::remove_file(path).ok();
    }

    #[test]
    fn libc_fsync_error_on_invalid_negative_fd() {
        let res = unsafe { libc_fsync(-1) };
        assert_eq!(res, -1, "fsync should fail with EBADF on negative fd");
    }

    #[test]
    fn libc_fsync_error_on_fd_after_close() {
        let (mut file, path) = temp_file();
        writeln!(file, "data").expect("write");
        let fd = file.into_raw_fd();
        // Close the fd.
        let _ = unsafe { File::from_raw_fd(fd) };
        // Now use the same raw value – it should be invalid.
        let res = unsafe { libc_fsync(fd) };
        assert_eq!(res, -1, "fsync should fail on a closed fd");
        fs::remove_file(path).ok();
    }

    #[test]
    #[cfg(not(target_os = "windows"))] // fd range assumptions are Unix‑specific
    fn libc_fsync_adversarial_huge_fd() {
        // Use a value far beyond any reasonable fd limit.
        let huge_fd = std::i32::MAX;
        let res = unsafe { libc_fsync(huge_fd) };
        assert_eq!(res, -1, "fsync should
