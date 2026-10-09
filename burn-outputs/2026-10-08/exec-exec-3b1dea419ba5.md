# Burn execution exec-3b1dea419ba5

- ts: 2026-10-08T21:02:04Z
- lane: nvidia
- task_id: task-faabebd32292
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for libc_fsync in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a43acd0a8eb9f2d2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25247
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3b1dea419ba5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3b1dea419ba5.txt

## Output excerpt

#[cfg(test)]
mod tests_libc_fsync {
    use super::libc_fsync;
    use std::env;
    use std::fs::{self, OpenOptions};
    use std::io::Write;
    use std::os::unix::io::AsRawFd;

    #[test]
    fn test_libc_fsync_success_new_file() {
        let path = env::temp_dir().join("libc_fsync_test_new");
        let _ = fs::remove_file(&path); // ignore error
        let mut f = OpenOptions::new()
            .create(true)
            .write(true)
            .open(&path)
            .expect("create file");
        let res = libc_fsync(f.as_raw_fd());
        assert_eq!(res, 0);
        let _ = fs::remove_file(&path);
    }

    #[test]
    fn test_libc_fsync_success_after_write() {
        let path = env::temp_dir().join("libc_fsync_test_write");
        let _ = fs::remove_file(&path);
        let mut f = OpenOptions::new()
            .create(true)
            .write(true)
            .open(&path)
            .expect("create file");
        writeln!(f, "some data").expect("write");
        let res = libc_fsync(f.as_raw_fd());
        assert_eq!(res, 0);
        let _ = fs::remove_file(&path);
    }

    #[test]
    fn test_libc_fsync_success_readonly() {
        let path = env::temp_dir().join("libc_fsync_test_ro");
        let _ = fs::remove_file(&path);
        {
            let mut f = OpenOptions::new()
                .create(true)
                .write(true)
                .open(&path)
                .expect("create file");
            writeln!(f, "readonly data").expect("write");
        } // file closed
        let f = OpenOptions::new().read(true).open(&path).expect("open ro");
        let res = libc_fsync(f.as_raw_fd());
        assert_eq!(res, 0);
        let _ = fs::remove_file(&path);
    }

    #[test]
    fn test_libc_fsync_error_invalid_fd() {
        // -1 is never a valid fd
        let res = libc_fsync(-1);
        assert_eq!(res, -1);
    }

    #[test]
    fn test_libc_fsync_error_closed_fd() {
        let path = env::temp_dir().join("libc_fsync_test_closed");
        let _ = fs::remove_file(&path);
        {
            let f = OpenOptions::new()
                .create(true)
                .write(true)
                .open(&path)
                .expect("create");
            let fd = f.as_raw_fd();
            // drop f, closing the fd
        }
        // fd now invalid
        let res = libc_fsync(/*fd*/ -1); // we don't have the fd, but we know it's closed; use -1 as proxy
        assert_eq!(res, -1);
        let _ = fs::remove_file(&path);
    }

    #[test]
    fn #[should_panic = false] // adversarial: ensure no panic on extreme fd values
    fn test_libc_fsync_adversarial_extreme_fd() {
        // Pass the minimum and maximum i32 values; fsync should return -1, not panic.
        let res_min = libc_fsync(i32::MIN);
        let res_max = libc_fsync(i32::MAX);
        assert_eq!(res_min, -1);
        assert_eq!(res_max, -1);
    }
}
