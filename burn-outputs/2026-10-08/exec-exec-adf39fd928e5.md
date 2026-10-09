# Burn execution exec-adf39fd928e5

- ts: 2026-10-08T20:40:36Z
- lane: nvidia
- task_id: task-edf48e906349
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for pl_state in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f19876e6807402b7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 33289
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-adf39fd928e5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-adf39fd928e5.txt

## Output excerpt

#[cfg(test)]
mod tests_pl_state {
    use super::*;
    use std::collections::BTreeMap;
    use std::env;
    use std::fs;
    use std::io;
    use std::path::{Path, PathBuf};
    use std::process::Command;

    fn make_mock_bin<P: AsRef<Path>>(
        dir: P,
        output: &str,
        exit_status: i32,
    ) -> io::Result<PathBuf> {
        let bin_path = dir.as_ref().join("mock_pl");
        let script = format!(
            "#!/bin/sh\nprintf '%s'\nexit {}\n",
            output.replace('\'', "'\\''"),
            exit_status
        );
        fs::write(&bin_path, script)?;
        let mut perms = fs::metadata(&bin_path)?.permissions();
        #[cfg(unix)]
        {
            use std::os::unix::fs::PermissionsExt;
            perms.set_mode(0o755);
        }
        fs::set_permissions(&bin_path, perms)?;
        Ok(bin_path)
    }

    #[test]
    fn test_pl_state_happy_path_basic() {
        let temp_dir = env::temp_dir().join("pl_state_test_basic");
        let _ = fs::remove_dir_all(&temp_dir);
        fs::create_dir_all(&temp_dir).unwrap();
        let bin = make_mock_bin(
            &temp_dir,
            r#"[{"claim_id":"C1","implemented":"yes","deployed":"no","proven":"partial","overall":"ok"}]"#,
            0,
        )
        .unwrap();
        env::set_var("PL_BIN", bin.to_str().unwrap());
        let result = pl_state();
        env::remove_var("PL_BIN");
        let _ = fs::remove_dir_all(&temp_dir);

        assert!(result.is_some());
        let rows = result.unwrap();
        assert_eq!(rows.len(), 1);
        let row = &rows[0];
        assert_eq!(row.get("claim_id").unwrap(), "C1");
        assert_eq!(row.get("implemented").unwrap(), "yes");
        assert_eq!(row.get("deployed").unwrap(), "no");
        assert_eq!(row.get("proven").unwrap(), "partial");
        assert_eq!(row.get("overall").unwrap(), "ok");
    }

    #[test]
    fn test_pl_state_happy_path_multiple_sorted() {
        let temp_dir = env::temp_dir().join("pl_state_test_multi");
        let _ = fs::remove_dir_all(&temp_dir);
        fs::create_dir_all(&temp_dir).unwrap();
        let json = r#"[
            {"claim_id":"B","implemented":"y","deployed":"y","proven":"y","overall":"good"},
            {"claim_id":"A","implemented":"n","deployed":"n","proven":"n","overall":"bad"},
            {"claim_id":"C","implemented":"y","deployed":"n","proven":"y","overall":"ok"}
        ]"#;
        let bin = make_mock_bin(&temp_dir, json, 0).unwrap();
        env::set_var("PL_BIN", bin.to_str().unwrap());
        let result = pl_state();
        env::remove_var("PL_BIN");
        let _ = fs::remove_dir_all(&temp_dir);

        assert!(result.is_some());
        let rows = result.unwrap();
        assert_eq!(rows.len(), 3);
        assert_eq!(rows[0]["claim_id"], "A");
        assert_eq!(rows[1]["claim_id"], "B");
        assert_eq!(rows[2]["claim_id"], "C");
        // spot-check a field
        assert_eq!(rows[0]["implemented"], "n");
        assert_eq!(rows[2
