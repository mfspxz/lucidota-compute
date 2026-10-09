# Burn execution exec-b4f721f947ac

- ts: 2026-10-08T20:29:50Z
- lane: nvidia
- task_id: task-25734e541a0e
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for libc_fsync in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7078400937a0c5b2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 37516
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b4f721f947ac"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b4f721f947ac.txt

## Output excerpt

#[cfg(test)]
mod tests_libc_fsync {
    use super::*;
    use std::fs::File;
    use std::io::Write;
    use std::os::unix::io::AsRawFd;
    use std::env;
    use std::path::PathBuf;

    #[test]
    fn test_libc_fsync_success_on_writable_file() {
        let mut temp_path = env::temp_dir();
        temp_path.push(format!("test_fsync_{}.tmp", rand::random::<u64>()));
        let mut file = File::create(&temp_path).expect("create temp file");
        writeln!(file, "some data").expect("write to file");
        file.flush().expect("flush");
        let fd = file.as_raw_fd();
        let res = unsafe { libc_fsync(fd) };
        assert_eq!(res, 0, "fsync should succeed on a valid writable fd");
        let _ = std::fs::remove_file(temp_path);
    }

    #[test]
    fn test_libc_fsync_success_on_readonly_file() {
        let mut temp_path = env::temp_dir();
        temp_path.push(format!("test_fsync_ro_{}.tmp", rand::random::<u64>()));
        {
            let mut file = File::create(&temp_path).expect("create temp file");
            writeln!(file, "readonly data").expect("write");
        }
        let file = File::open(&temp_path).expect("open for read");
        let fd = file.as_raw_fd();
        let res = unsafe { libc_fsync(fd) };
        assert_eq!(res, 0, "fsync should succeed on a valid readonly fd");
        let _ = std::fs::remove_file(temp_path);
    }

    #[test]
    fn test_libc_fsync_error_on_closed_fd() {
        let mut temp_path = env::temp_dir();
        temp_path.push(format!("test_fsync_closed_{}.tmp", rand::random::<u64>()));
        let mut file = File::create(&temp_path).expect("create temp file");
        writeln!(file, "data").expect("write");
        let fd = file.as_raw_fd();
        drop(file); // close the fd
        let res = unsafe { libc_fsync(fd) };
        assert_eq!(res, -1, "fsync should fail on a closed fd");
        let _ = std::fs::remove_file(temp_path);
    }

    #[test]
    fn test_libc_fsync_error_on_invalid_fd_negative() {
        let res = unsafe { libc_fsync(-1) };
        assert_eq!(res, -1, "fsync should fail with fd = -1");
    }

    #[test]
    fn test_libc_fsync_error_on_invalid_fd_large() {
        let res = unsafe { libc_fsync(i32::MAX) };
        assert_eq!(res, -1, "fsync should fail with an out‑of‑range fd");
    }

    #[test]
    #[should_panic]
    fn test_libc_fsync_adversarial_hostile_caller() {
        // Pass a fd that is actually a pointer to stack data (by transmuting an arbitrary usize).
        // This is undefined behaviour; we expect the test to panic or crash, which the harness
        // will treat as a failure. The purpose is to demonstrate that the function does not
        // validate its input beyond the kernel's checks.
        let fake_fd: i32 = 0xdead_beef as i32;
        let _ = unsafe { libc_syc(fake_fd) };
    }
}
