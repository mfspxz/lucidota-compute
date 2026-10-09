# Burn execution exec-6e42ed0b25de

- ts: 2026-10-08T20:35:58Z
- lane: nvidia
- task_id: task-6352e9435dd3
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for libc_fsync in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 44060422b15033b6
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18108
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6e42ed0b25de"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6e42ed0b25de.txt

## Output excerpt

#[cfg(test)]
#[cfg(unix)]
mod tests_libc_fsync {
    use super::*;
    use std::env;
    use std::fs::{File, OpenOptions};
    use std::io::Write;
    use std::os::unix::io::AsRawFd;

    fn temp_path() -> std::path::PathBuf {
        let mut p = env::temp_dir();
        p.push(format!("test_libc_fsync_{}", std::process::id()));
        p
    }

    #[test]
    fn test_fsync_new_file_rw() {
        let path = temp_path();
        let mut file = File::create(&path).expect("create file");
        writeln!(file, "hello").expect("write");
        let fd = file.as_raw_fd();
        let ret = unsafe { libc_fsync(fd) };
        assert_eq!(ret, 0);
        let _ = std::fs::remove_file(&path);
    }

    #[test]
    fn test_fsync_open_ro() {
        let path = temp_path();
        {
            let mut file = File::create(&path).expect("create");
            writeln!(file, "data").expect("write");
        }
        let file = File::open(&path).expect("open ro");
        let fd = file.as_raw_fd();
        let ret = unsafe { libc_fsync(fd) };
        assert_eq!(ret, 0);
        let _ = std::fs::remove_file(&path);
    }

    #[test]
    fn test_fsync_after_write() {
        let path = temp_path();
        let mut file = File::create(&path).expect("create");
        writeln!(file, "first line").expect("write");
       
