# Burn execution exec-5a17250dc855

- ts: 2026-10-08T21:09:43Z
- lane: nvidia
- task_id: task-08e74a2a9899
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for pl_state in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2fd924e0f50f8fff
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18299
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5a17250dc855"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5a17250dc855.txt

## Output excerpt

#[cfg(test)]
mod tests_pl_state {
    use super::*;
    use std::collections::BTreeMap;
    use std::env;
    use std::fs;
    use std::io::Write;
    use std::process::Command;
    use std::temp_dir;

    fn mock_bin(json: &str) -> std::path::PathBuf {
        let tmp_dir = temp_dir();
        let bin_path = tmp_dir.join("pl_mock");
        let mut fs::File::create(&bin_path)
            .expect("create mock binary")
            .write_all(
                format!(
                    "#!/bin/sh\nprintf '%s' '{json}'",
                    json = json
                )
                .as_bytes(),
            )
            .expect("write mock binary");
        #[cfg(unix)]
        {
            use std::os::unix::fs::PermissionsExt;
            let mut perms = fs::metadata(&bin_path)
                .expect("metadata")
                .permissions();
            perms.set_mode(0o755);
            fs::set_permissions(&bin_path, perms).expect("set exec");
        }
        bin_path
    }

    #[test]
    fn pl_state_empty_array() {
        let bin = mock_bin("[]");
        env::set_var("PL_BIN", bin);
        let out = pl_state().expect("pl_state returned Some");
        assert!(out.is_empty());
    }

    #[test]
    fn pl_state_single_entry() {
        let json = r#"[{"claim_id":"c1","implemented":"yes","deployed":"no","proven":"partial","overall":"ok"}]"#;
        let bin = mock_bin(json);
        env::set_var("PL_BIN", bin);
        let out = pl_state().expect("pl_state returned Some");
        assert_eq!(out.len(), 1);
        let m = &out[0];
        assert_eq!(m.get("claim_id"), Some(&"c1".to_string()));
        assert_eq!(m.get("implemented"), Some(&"yes".to_string()));
        assert_eq!(m.get("deployed"), Some(&"no".to_string()));
        assert_eq!(m.get("proven"), Some(&"partial".to_string()));
        assert_eq!(m.get("overall"), Some(&"ok".to_string()));
    }

    #[test]
    fn pl_state_multiple_sorted() {
        let json = r#"[
            {"claim_id":"zebra","implemented":"?","deployed":"?","proven":"?","overall":"?"},
            {"claim_id":"alpha","implemented":"?","deployed":"?","proven":"?","overall":"?"}
        ]"#;
        let bin = mock_bin(json);
        env::set_var("PL_BIN", bin);
        let out = pl_state().expect("pl_state returned Some");
        assert_eq!(out.len(), 2);
        assert_eq!(out[0]["claim_id"], "alpha");
        assert_eq!(out[1]["claim_id"], "zebra");
    }

    #[test]
    fn pl_state_binary_not_found() {
        env::remove_var("PL_BIN");
        let out = pl_state();
        assert!(out.is_none());
    }

    #[test]
    fn pl_state_command_fails() {
        let bin = mock_bin("");
        // Make script exit with non-zero
        let tmp_dir = temp_dir();
        let fail_bin = tmp_dir.join("pl_fail");
        let mut f = fs::File::create(&fail_bin).expect("create fail binary");
        writeln!(f, "#!/bin/sh\nexit 1").expect("write fail script");
        #[cfg(unix)]
        {
            use
