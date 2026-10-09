# Burn execution exec-d854ca311d0d

- ts: 2026-10-08T20:37:27Z
- lane: nvidia
- task_id: task-9dbbd195b541
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for canon_dir in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5f98031208aae942
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21314
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d854ca311d0d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d854ca311d0d.txt

## Output excerpt

#[cfg(test)]
mod tests_canon_dir {
    use super::*;
    use std::env;
    use std::ffi::OsString;
    use std::path::PathBuf;

    fn with_canon_dir<F>(val: Option<&str>, f: F)
    where
        F: FnOnce(),
    {
        let prev = env::var_os("CANON_DIR");
        match val {
            Some(v) => env::set_var("CANON_DIR", v),
            None => env::remove_var("CANON_DIR"),
        }
        let _ = f();
        match prev {
            Some(v) => env::set_var("CANON_DIR", v),
            None => env::remove_var("CANON_DIR"),
        }
    }

    fn with_canon_dir_os<F>(val: Option<OsString>, f: F)
    where
        F: FnOnce(),
    {
        let prev = env::var_os("CANON_DIR");
        match val {
            Some(v) => env::set_var("CANON_DIR", &v),
            None => env::remove_var("CANON_DIR"),
        }
        let _ = f();
        match prev {
            Some(v) => env::set_var("CANON_DIR", &v),
            None => env::remove_var("CANON_DIR"),
        }
    }

    #[test]
    fn test_default_path() {
        with_canon_dir(None, || {
            assert_eq!(canon_dir(), PathBuf::from("/home/hatch/workspace/canon
