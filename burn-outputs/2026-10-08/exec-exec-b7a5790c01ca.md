# Burn execution exec-b7a5790c01ca

- ts: 2026-10-08T20:55:19Z
- lane: nvidia
- task_id: task-0b53a225e999
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for libc_fsync in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7c048198ba6adac0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13774
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b7a5790c01ca"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b7a5790c01ca.txt

## Output excerpt

#[cfg(test)]
mod tests_libc_fsync {
    use super::libc_fsync;
    use std::fs::{File, remove_file};
    use std::io::{Write, Seek, SeekFrom};
    use std::os::unix::io::AsRawFd;

    #[test]
    fn test_libc_fsync_success() {
        let mut f = File::create("test_fsync_success.tmp").expect("create");
        f.write_all(b"hello world").expect("write");
        f.flush().expect("flush");
        let fd = f.as_raw_fd();
        let res = unsafe { libc_fsync(fd) };
        assert_eq!(res, 0);
        let _ = remove_file("test_fsync_success.tmp");
    }

    #[test]
    fn test_libc_fsync_boundary_empty() {
        let mut f = File::create("test_fsync_empty.tmp").expect("create");
        f.flush().expect("flush");
        let fd = f.as_raw_fd();
        let res = unsafe { libc_fsync(fd) };
        assert_eq!(res, 0);
        let _ = remove_file("test_fsync_empty.tmp");
    }

    #[test]
    fn test_libc_fsync_after_seek() {
        let mut f = File::create("test_fsync_seek.tmp").expect("create");
        f.write_all(b"data").expect("write");
        f.seek(SeekFrom::Start(0)).expect("seek");
        f.flush().expect("flush");
        let fd = f.as_raw_fd();
        let res = unsafe { libc_fsync(fd) };
        assert_eq!(res, 0);
        let _ = remove_file("test_fsync_seek.tmp");
    }

    #[test]
    fn test_libc_fsync_invalid_fd() {
        let res = unsafe { libc_fsync(-1) };
        assert_eq!(res, -1);
    }

    #[test]
    fn test_libc_fsync_closed_fd() {
        let mut f = File::create("test_fsync_closed.tmp").expect("create");
        f.write_all(b"test").expect("write");
        let fd = f.as_raw_fd();
        drop(f); // close the file
        let res = unsafe { libc_fsync(fd) };
        assert_eq!(res, -1);
        let _ = remove_file("test_fsync_closed.tmp");
    }

    #[test]
    fn test_libc_fsync_adversarial_directory() {
        // Open the current directory as a read-only file descriptor.
        let dir = File::open(".").expect("open cwd");
        let fd = dir.as_raw_fd();
        // fsync on a directory should not panic; accept any valid return.
        let res = unsafe { libc_fsync(fd) };
        assert!(res == 0 || res == -1);
    }
}
