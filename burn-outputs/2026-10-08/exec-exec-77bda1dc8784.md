# Burn execution exec-77bda1dc8784

- ts: 2026-10-08T20:24:15Z
- lane: nvidia
- task_id: task-4301921e274e
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for pl_state in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0493a34304e1cb9a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21368
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-77bda1dc8784"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-77bda1dc8784.txt

## Output excerpt

#[cfg(test)]
mod tests_pl_state {
    use super::*;
    use std::env;
    use std::fs;
    use std::io::Write;
    use std::process;

    /// Helper: create an executable mock binary at a temporary path,
    /// run `pl_state` with it, then clean up.
    fn with_mock_bin<F>(mut f: F) -> Option<Vec<BTreeMap<String, String>>>
    where
        F: FnMut(&std::path::Path) -> std::io::Result<()>,
    {
        let mut dir = env::temp_dir();
        dir.push(format!("pl_test_{}", process::id()));
        let mut file = fs::OpenOptions::new()
            .create(true)
            .write(true)
            .execute(true)
            .open(&dir)
            .expect("create mock binary");
        f(&dir).expect("write mock binary");
        env::set_var("PL_BIN", &dir);
        let res = pl_state();
        env::remove_var("PL_BIN");
        let _ = fs::remove_file(&dir);
        res
    }

    #[test]
    fn test_happy_path_multiple_entries() {
        let json = r#"[
            {"claim_id":"c2","implemented":"yes","deployed":"no","proven":"partial","overall":"ok"},
            {"claim_id":"c1","implemented":"no","deployed":"yes","proven":"no","overall":"bad"}
        ]"#;
        let res = with_mock_bin(|path| {
            let mut f = fs::File::create(path)?;
            f.write_all(json.as_bytes())?;
            Ok(())
        });
        assert!(res.is_some());
        let rows = res.unwrap();
        assert_eq!(rows.len(), 2);
        assert_eq!(rows[0]["claim_id"], "c1");
        assert_eq!(rows[1]["claim_id"], "c2");
        assert_eq!(rows[0]["implemented"],
