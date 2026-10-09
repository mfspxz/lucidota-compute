# Burn execution exec-98ae386c8f77

- ts: 2026-10-08T20:45:58Z
- lane: nvidia
- task_id: task-544f8b8861bf
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for cmd_claim in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b717a88a3bb09cb7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24231
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-98ae386c8f77"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-98ae386c8f77.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_claim {
    use super::cmd_claim;
    use std::collections::BTreeMap;
    use std::env;
    use std::fs;
    use std::process::ExitCode;

    fn with_temp_dir<F>(f: F)
    where
        F: FnOnce(),
    {
        let base = env::temp_dir().join("ledger_test");
        let _ = fs::remove_dir_all(&base);
        fs::create_dir_all(&base).unwrap();
        let prev = env::current_dir().unwrap();
        env::set_current_dir(&base).unwrap();
        let result = std::panic::catch_unwind(|| f());
        let _ = env::set_current_dir(&prev);
        let _ = fs::remove_dir_all(&base);
        result.unwrap();
    }

    fn run_claim(kv: BTreeMap<String, String>) -> ExitCode {
        cmd_claim(&kv)
    }

    fn ledger_line_count() -> usize {
        fs::read_to_string("ledger.json")
            .ok()
            .map(|s| s.lines().count())
            .unwrap_or(0)
    }

    #[test]
    fn happy_path_new_claim() {
        with_temp_dir(|| {
            let mut kv = BTreeMap::new();
            kv.insert("id".into(), "claim1".into());
            kv.insert("text".into(), "hello".into());
            let code = run_claim(kv);
            assert_eq!(code.code(), 0);
            assert_eq!(ledger_line_count(), 1);
        });
    }

    #[test]
    fn happy_path_duplicate_same_text() {
        with_temp_dir(|| {
            let mut kv = BTreeMap::new();
            kv.insert("id".into(), "dup".into());
            kv.insert("text".into(), "same".into());
            let _ = run_claim(kv.clone()); // first insert
            let code = run_claim(kv);
            assert_eq!(code.code(), 0);
            assert_eq!(ledger_line_count(), 1); // no new line added
        });
    }

    #[test]
    fn happy_path_with_tags() {
       
