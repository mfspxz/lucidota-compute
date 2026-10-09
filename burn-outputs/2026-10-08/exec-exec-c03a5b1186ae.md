# Burn execution exec-c03a5b1186ae

- ts: 2026-10-08T20:46:55Z
- lane: nvidia
- task_id: task-9d069c65b565
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for pl_state in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9da5eede3b7d9b07
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25406
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c03a5b1186ae"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c03a5b1186ae.txt

## Output excerpt

#[cfg(test)]
mod tests_pl_state {
    use super::*;
    use std::collections::BTreeMap;
    use std::env;
    use std::fs::{self, File};
    use std::io::Write;
    use std::path::PathBuf;

    fn mock_bin(json: &str) -> PathBuf {
        let dir = env::temp_dir();
        let name = format!(
            "pl_mock_{}_{}",
            module_path!(),
            line!()
        );
        let path = dir.join(name);
        let mut f = File::create(&path).expect("create mock binary");
        writeln!(f, "#!/bin/sh").expect("write shebang");
        let escaped = json.replace('\'', "'\\''");
        writeln!(f, "echo '{}'", escaped).expect("write echo");
        #[cfg(unix)]
        {
            use std::os::unix::fs::PermissionsExt;
            let mut perms = f.metadata()
                .expect("metadata")
                .permissions();
            perms.set_mode(0o755);
            f.set_permissions(perms).expect("set permissions");
        }
        path
    }

    fn cleanup(path: &PathBuf) {
        let _ = fs::remove_file(path);
    }

    #[test]
    fn test_pl_state_happy_normal() {
        let json = r#"[
            {"claim_id":"c2","implemented":"yes","deployed":"no","proven":"maybe","overall":"low"},
            {"claim_id":"c1","implemented":"no","deployed":"yes","proven":"yes","overall":"high"}
        ]"#;
        let bin = mock_bin(json);
        env::set_var("PL_BIN", bin.to_string_lossy().as_ref());
        let res = pl_state().expect("some output");
        cleanup(&bin);
        assert_eq!(res.len(), 2);
        assert_eq!(res[0]["claim_id"], "c1");
        assert_eq!(res[0]["implemented"], "no");
        assert_eq!(res[0]["deployed"], "yes");
        assert_eq!(res[0]["proven"], "yes");
        assert_eq!(res[0]["overall"], "high");
        assert_eq!(res[1]["claim_id"], "c2");
        assert_eq!(res[1]["implemented"], "yes");
        assert_eq!(res[1]["deployed"], "no");
        assert_eq!(res[1]["proven"], "maybe");
        assert_eq!(res[1]["overall"], "low");
    }

    #[test]
    fn test_pl_state_happy_single() {
        let json = r#"[{"claim_id":"only","implemented":"?","deployed":"?","proven":"?","overall":"?"}]"#;
        let bin = mock_bin(json);
        env::set_var("PL_BIN", bin.to_string_lossy().as_ref());
        let res = pl_state().expect("some output");
        cleanup(&bin);
        assert_eq!(res.len(), 1);
        assert_eq!(res[0]["claim_id"], "only");
        assert_eq!(res[0]["implemented"], "?");
        assert_eq!(res[0]["deployed"], "?");
        assert_eq!(res[0]["proven"], "?");
        assert_eq!(res[0]["overall"], "?");
    }

    #[test]
    fn test_pl_state_happy_empty_array() {
        let json = r#"[]"#;
        let bin = mock_bin(json);
        env::set_var("PL_BIN", bin.to_string_lossy().as_ref());
        let res = pl_state().expect("some output");
        cleanup(&bin);
        assert!(res.is_empty());
    }

    #[test]
    fn test_pl_state_error_non_zero_exit() {
        let bin = moc
