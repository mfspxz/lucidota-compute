# Burn execution exec-398bf779e788

- ts: 2026-10-08T20:15:32Z
- lane: nvidia
- task_id: task-be8d1a4eaa18
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for libc_fsync in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d88cdd54ab7cbe6c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26768
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-398bf779e788"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-398bf779e788.txt

## Output excerpt

#[cfg(test)]
mod tests_libc_fsync {
    use super::libc_fsync;
    use std::fs::{File, OpenOptions};
    use std::io::{self, Write};
    use std::os::unix::io::AsRawFd;
    use std::net::{TcpListener, TcpStream};
    use std::thread;

    #[test]
    fn test_libc_fsync_success() {
        let path = "test_libc_fsync_success.txt";
        let mut f = OpenOptions::new()
            .create(true)
            .write(true)
            .truncate(true)
            .open(path)
            .expect("create file");
        writeln!(f, "ok").expect("write");
        f.flush().expect("flush");
        let res = unsafe { libc_fsync(f.as_raw_fd()) };
        assert_eq!(res, 0, "fsync should succeed on a regular file");
        let _ = std::fs::remove_file(path);
    }

    #[test]
    fn test_libc_fsync_invalid_fd() {
        let res = unsafe { libc_fsync(-1) };
        assert_eq!(res, -1, "fsync on invalid fd should return -1");
    }

    #[test]
    fn test_libc_fsync_on_zero_device() {
        let f = File::open("/dev/zero").expect("open /dev/zero");
        let res
