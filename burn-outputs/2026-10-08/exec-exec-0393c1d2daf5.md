# Burn execution exec-0393c1d2daf5

- ts: 2026-10-08T20:50:12Z
- lane: nvidia
- task_id: task-1f1f5ab48d7b
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for pl_state in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 72e231b7053444d1
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27971
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0393c1d2daf5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0393c1d2daf5.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_pl_state {
    use super::*;
    use std::collections::BTreeMap;
    use std::env;
    use std::fs::{self, File, OpenOptions};
    use std::io::Write;
    use std::process::Command;
    use std::os::unix::fs::PermissionsExt;
    use std::path::PathBuf;

    /// Creates a temporary executable that prints `output` when invoked
    /// with any arguments and returns a success exit code.
    fn make_fake_bin(output: &str) -> PathBuf {
        let temp_dir = env::temp_dir();
        let bin_name = format!("pl_test_{}", std::process::id());
        let bin_path = temp_dir.join(bin_name);
        let mut bin_file = OpenOptions::new()
            .create(true)
            .write(true)
            .truncate(true)
            .open(&bin_path)
            .expect("failed to create fake binary");
        writeln!(
            bin_file,
            "#!/usr/bin/env sh\nprintf '%s' '{}'",
            output.replace('\'', "'\\''")
        )
        .expect("failed to write fake binary");
        // make executable
        let mut perms = bin_file
            .metadata()
            .expect("failed to metadata")
            .permissions();
        perms.set_mode(0o755);
        bin_file
            .set_permissions(perms)
            .expect("failed to set executable");
        bin_path
    }

    #[test]
    fn happy_path_basic() {
        let json = r#"[
            {"claim_id":"C2","implemented":"yes","deployed":"no","proven":"partial","overall":"ok"},
            {"claim_id":"C1","implemented":"no","deployed":"yes","proven":"none","overall":"bad"}
        ]"#;
        let bin = make_fake_bin(json);
        env::set_var("PL_BIN", bin.to_string_lossy());
        let result = pl_state().expect("pl_state returned None");
        assert_eq!(result.len(), 2);
        // sorted by claim_id
        assert_eq!(result[0]["claim_id"], "C1");
        assert_eq!(result[0]["implemented"], "no");
        assert_eq!(result[0]["deployed"], "yes");
        assert_eq!(result[0]["proven"], "none");
        assert_eq!(result[0]["overall"], "bad");
        assert_eq!(result[1]["claim_id"], "C2");
        assert_eq!(result[1]["implemented"], "yes");
        assert_eq!(result[1]["deployed"], "no");
        assert_eq!(result[1]["proven"], "partial");
        assert_eq!(result[1]["overall"], "ok");
    }

    #[test]
    fn happy_path_missing_fields() {
        let json = r#"[
            {"claim_id":"A","implemented":"yes"},
            {"deployed":"yes","proven":"full"},
            {}
        ]"#;
        let bin = make_fake_bin(json);
        env::set_var("PL_BIN", bin.to_string_lossy());
        let result = pl_state().expect("pl_state returned None");
        assert_eq!(result.len(), 3);
        // check defaults
        assert_eq!(result[0]["claim_id"], "A");
        assert_eq!(result[0]["implemented"], "yes");
        assert_eq!(result[0]["deployed"], "?");
        assert_eq!(result[0]["proven"], "?");
        assert_eq!(result[0]["overall"], "?"
