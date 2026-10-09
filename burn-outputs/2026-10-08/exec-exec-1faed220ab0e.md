# Burn execution exec-1faed220ab0e

- ts: 2026-10-08T20:47:08Z
- lane: nvidia
- task_id: task-b7ab3ab9456d
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for canon_dir in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d04e705f80884ee8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20151
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1faed220ab0e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1faed220ab0e.txt

## Output excerpt

#[cfg(test)]
mod tests_canon_dir {
    use super::*;
    use std::env;
    use std::fs::{File, OpenOptions, Permissions};
    use std::io::Write;
    use std::path::PathBuf;

    #[test]
    fn test_canon_dir_default() {
        env::remove_var("CANON_DIR");
        assert_eq!(canon_dir(), PathBuf::from("/home/hatch/workspace/canon"));
    }

    #[test]
    fn test_canon_dir_custom() {
        env::set_var("CANON_DIR", "/tmp/mycanon");
        assert_eq!(canon_dir(), PathBuf::from("/tmp/mycanon"));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_canon_dir_boundary_empty() {
        env::set_var("CANON_DIR", "");
        assert_eq!(canon_dir(), PathBuf::from(""));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_canon_dir_leads_to_unknown_kind_error() {
        let tmp = env::temp_dir();
        env::set_var("CANON_DIR", tmp.to_string_lossy().as_ref());
        match file_for("nonexistent_kind") {
            Err(StoreError::Semantic(msg)) => {
                assert!(msg.contains("unknown record kind"));
            }
            other => panic!("expected Semantic error, got {:?}", other),
        }
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_canon_dir_leads_to_io_error_on_permission_denied() {
        let dir = env::temp_dir();
        env::set_var("CANON_DIR", dir.to_string_lossy().as_ref());
        let kind = "constitution";
        let path = file_for(kind).expect("file_for should succeed");
        // Create a file
        {
            let mut f = File::create(&path).expect("create file");
            writeln!(f, "{{\"schema\":2}}").expect("write file");
        }
        // Remove read permissions
        #[cfg(unix)]
        {
            use std::os::unix::fs::PermissionsExt;
            let mut perms = OpenOptions::new()
                .read(true)
                .open(&path)
                .expect("open for metadata")
                .metadata()
                .expect("metadata")
                .permissions();
            perms.set_mode(0o000);
            std
