# Burn execution exec-625a68817a7a

- ts: 2026-10-08T20:37:12Z
- lane: nvidia
- task_id: task-6e51cbf40184
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for pl_state in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 62e378d5b2da01f0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22864
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-625a68817a7a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-625a68817a7a.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_pl_state {
    use super::*;
    use std::collections::BTreeMap;
    use std::env;
    use std::fs;
    use std::io::Write;
    use std::path::{Path, PathBuf};

    fn set_pl_bin<P: AsRef<Path>>(path: P) {
        env::set_var("PL_BIN", path.as_ref().to_string_lossy().as_ref());
    }

    fn restore_pl_bin(original: Option<String>) {
        match original {
            Some(v) => env::set_var("PL_BIN", v),
            None => env::remove_var("PL_BIN"),
        }
    }

    /// Creates an executable file at `tmpdir/mock_pl` that prints `json_str` and exits 0.
    fn mock_binary(tmpdir: &Path, json_str: &str) -> PathBuf {
        let bin_path = tmpdir.join("mock_pl");
        let mut f = fs::File::create(&bin_path).expect("create mock binary");
        writel!(
            f,
            "#!/usr/bin/env bash\n\
             echo '{json_str}'\n"
        )
        .expect("write mock binary");
        // make executable
        let mut perms = f.metadata().expect("metadata").permissions();
        perms.set_mode(0o755);
        f.set_permissions(perms).expect("set permissions");
        bin_path
    }

    fn run_with_mock<F>(json: &str, mut test: F)
    where
        F: FnMut(Option<Vec<BTreeMap<String, String>>>),
    {
        let tmpdir = env::temp_dir();
        let original = env::var("PL_BIN").ok();
        let bin = mock_binary(&tmpdir, json);
        set_pl_bin(&bin);
        let res = pl_state();
        restore_pl_bin(original);
        test(res);
    }

    #[test]
    fn happy_path_normal() {
        let json = r#"[
            {"claim_id":"C2","implemented":"yes","deployed":"no","proven":"partial","overall":"ok"},
            {"claim_id":"C1","implemented":"no","deployed":"yes","proven":"no","overall":"bad"}
        ]"#;
        run_with_mock(json, |res| {
            let rows = res.expect("should succeed");
            assert_eq!(rows.len(), 2);
            // sorted by claim_id
            assert_eq!(rows[0]["claim_id"], "C1");
            assert_eq!(rows[1]["claim_id"], "C2");
            // check values
            assert_eq!(rows[0]["implemented"], "no");
            assert_eq!(rows[0]["deployed"], "yes");
            assert_eq!(rows[0]["proven"], "no");
            assert_eq!(rows[0]["overall"], "bad");
            assert_eq!(rows[1]["implemented"], "yes");
            assert_eq!(rows[1]["deployed"], "no");
            assert_eq!(rows[1]["proven"], "partial");
            assert_eq!(rows[1]["overall"], "ok");
        });
    }

    #[test]
    fn happy_path_empty_array() {
        let json = r#"[]"#;
        run_with_mock(json, |res| {
            let rows = res.expect("should succeed");
            assert!(rows.is_empty());
        });
    }

    #[test]
    fn happy_path_missing_keys() {
        let json = r#"[
            {"claim_id":"A"},
            {"claim_id":"B","implemented":"yes"}
        ]"#;
        run_with_mock(json, |res| {
            let rows = res.expect("should succeed");
       
