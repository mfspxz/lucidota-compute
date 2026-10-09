# Burn execution exec-f15ba7108888

- ts: 2026-10-08T20:30:54Z
- lane: nvidia
- task_id: task-c3ca7632af77
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for pl_state in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: debc64a0d1f42efe
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 33733
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f15ba7108888"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f15ba7108888.txt

## Output excerpt

#[cfg(test)]
mod tests_pl_state {
    use super::pl_state;
    use std::collections::BTreeMap;
    use std::env;
    use std::fs;
    use std::io::Write;
    use std::os::unix::fs::PermissionsExt;
    use std::path::PathBuf;
    use serde_json::Value;

    fn make_mock_bin(json_output: &str, exit_code: i32) -> PathBuf {
        let dir = env::temp_dir();
        let file_path = dir.join(format!("mock_pl_{}", rand::random::<u64>()));
        let mut fs::File::create(&file_path)
            .expect("create mock binary")
            .write_all(
                format!(
                    "#!/usr/bin/env sh\nif [ \"$1\" = \"status\" ] && [ \"$2\" = \"--json\" ]; then\n    echo '{}'\n    exit {}\nelse\n    exit 1\nfi\n",
                    json_output, exit_code
                )
                .as_bytes(),
            )
            .expect("write mock binary");
        fs::set_permissions(
            &file_path,
            fs::Permissions::from_mode(0o755),
        )
        .expect("set executable");
        file_path
    }

    #[test]
    fn test_pl_state_happy_normal() {
        let json = r#"[{"claim_id":"C1","implemented":"yes","deployed":"no","proven":"partial","overall":"ok"},{"claim_id":"C2","implemented":"no","deployed":"yes","proven":"no","overall":"bad"}]"#;
        let bin = make_mock_bin(json, 0);
        env::set_var("PL_BIN", bin.to_str().unwrap());
        let result = pl_state().expect("should return Some");
        assert_eq!(result.len(), 2);
        assert_eq!(result[0]["claim_id"], "C1");
        assert_eq!(result[0]["implemented"], "yes");
        assert_eq!(result[1]["claim_id"], "C2");
        assert_eq!(result[1]["deployed"], "yes");
    }

    #[test]
    fn test_pl_state_happy_empty() {
        let json = "[]";
        let bin = make_mock_bin(json, 0);
        env::set_var("PL_BIN", bin.to_str().unwrap());
        let result = pl_state().expect("should return Some");
        assert!(result.is_empty());
    }

    #[test]
    fn test_pl_state_happy_single_missing() {
        let json = r#"[{"claim_id":"X","implemented":"yes"}]"#;
        let bin = make_mock_bin(json, 0);
        env::set_var("PL_BIN", bin.to_str().unwrap());
        let result = pl_state().expect("should return Some");
        assert_eq!(result.len(), 1);
        assert_eq!(result[0]["claim_id"], "X");
        assert_eq!(result[0]["implemented"], "yes");
        assert_eq!(result[0]["deployed"], "?");
        assert_eq!(result[0]["proven"], "?");
        assert_eq!(result[0]["overall"], "?");
    }

    #[test]
    fn test_pl_state_error_nonzero_exit() {
        let json = r#"[{"claim_id":"A"}]"#;
        let bin = make_mock_bin(json, 1);
        env::set_var("PL_BIN", bin.to_str().unwrap());
        assert!(pl_state().is_none());
    }

    #[test]
    fn test_pl_state_error_invalid_json() {
        let json = "not json";
        let bin = make_mock_bin(json, 0);
        env::set_var("PL_BIN", bin.to_str().unwrap());
        assert!(pl_state().is_none
