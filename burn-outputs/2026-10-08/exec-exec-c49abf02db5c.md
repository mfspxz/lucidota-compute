# Burn execution exec-c49abf02db5c

- ts: 2026-10-08T20:52:10Z
- lane: nvidia
- task_id: task-eea5d61b3922
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for libc_fsync in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 713e803d078cb69c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20619
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c49abf02db5c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c49abf02db5c.txt

## Output excerpt

#[cfg(test)]
mod tests_libc_fsync {
    use super::libc_fsync;
    use std::fs::{File, OpenOptions};
    use std::io::Write;
    use std::os::unix::io::AsRawFd;
    use std::temp::NamedTempFile;

    #[test]
    fn test_libc_fsync_success() {
        let mut file = NamedTempFile::new().unwrap();
        file.write_all(b"test data").unwrap();
        let fd = file.as_raw_fd();
        assert_eq!(libc_fsync(fd), 0);
    }

    #[test]
    fn test_libc_fsync_twice() {
        let mut file = NamedTempFile::new().unwrap();
        file.write_all(b"more data").unwrap();
        let fd = file.as_raw_fd();
        assert_eq!(libc_fsync(fd), 0);
        assert_eq!(libc_fsync(fd), 0);
    }

    #[test]
    fn test_libc_fsync_readonly() {
        let temp = NamedTempFile::new().unwrap();
        let mut opts = OpenOptions::new();
        opts.read(true);
        let ro_file = opts.open(temp.path()).unwrap();
        let fd = ro_file.as_raw_fd();
        assert_eq!(libc_fsync(fd), 0);
    }

    #[test]
    fn test_libc_fsync_invalid_fd() {
        assert!(libc_fsync(-1) < 0);
    }

    #[test]
    fn test_libc_fsync_closed_fd() {
        let mut file = NamedTempFile::new().unwrap();
        let fd = file.as_raw_fd();
        drop(file);
        assert!(libc_fsync(fd) < 0);
    }

    #[test]
    fn test_libc_fsync_hostile_fd() {
        assert!(libc_fsync(i32::MIN) < 0);
    }
}
