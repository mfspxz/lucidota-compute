# Burn execution exec-84cda3ab63b9

- ts: 2026-10-08T21:18:33Z
- lane: nvidia
- task_id: task-1c75c44b0a61
- kind: testgen_rs (round 18)
- objective: generate 6 unit tests for libc_fsync in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f90cdceb0d33c8b2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27328
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-84cda3ab63b9"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-84cda3ab63b9.txt

## Output excerpt

#[cfg(test)]
mod tests_libc_fsync {
    use super::libc_fsync;
    use std::env;
    use std::fs::{self, File, OpenOptions};
    use std::io::Write;
    use std::os::unix::io::AsRawFd;
    use std::os::unix::net::UnixStream;

    fn temp_path() -> std::path::PathBuf {
        let mut p = env::temp_dir();
        p.push(format!("libc_fsync_test_{}", std::process::id()));
        p
    }

    #[test]
    fn happy_path_new_file() {
        let path = temp_path();
        let mut f = OpenOptions::new()
            .create(true)
            .write(true)
            .truncate(true)
            .open(&path)
            .expect("create file");
        let res = libc_fsync(f.as_raw_fd());
        assert_eq!(res, 0, "fsync should succeed on a fresh file");
        let _ = fs::remove_file(&path);
    }

    #[test]
    fn happy_path_after_write() {
        let path = temp_path();
        let mut f = OpenOptions::new()
            .create(true)
            .write(true)
            .truncate(true)
            .open(&path)
            .expect("create file");
        writeln!(f, "some data").expect("write");
        let res = libc_fsync(f
