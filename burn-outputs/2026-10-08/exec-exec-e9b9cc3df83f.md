# Burn execution exec-e9b9cc3df83f

- ts: 2026-10-08T20:13:19Z
- lane: nvidia
- task_id: task-7b8425cca8cb
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for pl_state in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d77633baea723908
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18712
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e9b9cc3df83f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e9b9cc3df83f.txt

## Output excerpt

#[cfg(test)]
mod tests_pl_state {
    use super::*;
    use std::collections::BTreeMap;
    use std::env;
    use std::fs::{self, OpenOptions};
    use std::io::Write;
    use std::os::unix::fs::PermissionsExt;
    use std::path::{Path, PathBuf};
    use std::process::Command;

    /// Creates an executable file at a temporary location that, when invoked,
    /// writes `output` to stdout and exits with status 0.
    fn make_executable_bin<P: AsRef<Path>>(dir: &Path, output: &str) -> PathBuf {
        let bin_name = format!("pl_test_bin_{}", std::process::id());
        let bin_path = dir.join(bin_name);
        let mut file = OpenOptions::new()
            .create(true)
            .write(true)
            .truncate(true)
            .open(&bin_path)
            .expect("create temp binary");
        writel!(file, "#!/bin/sh\necho '{}'", output).expect("write script");
        file.set_permissions(
            fs::Permissions::from_mode(0o755),
        )
        .expect("set executable");
        bin_path
    }

    #[test]
    fn happy_path_simple() {
        let tmp = env::temp_dir();
        let bin = make_executable_bin(
            &tmp,
            r#"[{"claim_id":"42","implemented":"yes","deployed":"no","proven":"partial","overall":"ok"}]"#,
        );
        env::set_var("PL_BIN", bin.to_str().unwrap());
        let got = pl_state().expect("pl_state should succeed");
        let mut expected = BTreeMap::new();
        expected.insert("claim_id".to_string(), "42".to_string());
        expected.insert("implemented".to_string(), "yes".to_string());
        expected.insert("deployed".to_string(), "no".to_string());
        expected.insert("proven".to_string(), "partial".to_string());
        expected.insert("overall".to_string(), "ok".to_string());
        assert_eq!(got, vec![expected]);
    }

    #[test]
    fn happy_path_multiple_sorted() {
        let tmp = env::temp_dir();
        let bin = make_executable_bin(
            &tmp,
            r#"[{"claim_id":"b","implemented":"x","deployed":"y","proven":"z","overall":"w"},
                 {"claim_id":"a","implemented":"1","deployed":"2","proven":"3","overall":"4"}]"#,
        );
        env::set_var("PL_BIN", bin.to_str().unwrap());
        let got = pl_state().expect("pl_state should succeed");
        // Expect sorted by claim_id: a then b
        assert_eq!(got.len(), 2);
        assert_eq!(got[0]["claim_id"], "a");
        assert_eq!(got[1]["claim_id"], "b");
    }

    #[test]
    fn boundary_empty_array() {
        let tmp = env::temp_dir();
        let bin = make_executable_bin(&tmp, r#"[]"#);
        env::set_var("PL_BIN", bin.to_str().unwrap());
        assert_eq!(pl_state(), Some(vec![]));
    }

    #[test]
    fn error_path_command_not_found() {
        env::set_var("PL_BIN", "/this/definitely/does/not/exist");
        assert_eq!(pl_state(), None);
    }

    #[test]
    fn error_path_non_zero_exit() {
        // Use `false` which always exits with status 1.
        env::se
