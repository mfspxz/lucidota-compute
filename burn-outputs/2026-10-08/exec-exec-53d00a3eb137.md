# Burn execution exec-53d00a3eb137

- ts: 2026-10-08T20:33:02Z
- lane: nvidia
- task_id: task-c6ee9c918f69
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for read_strict in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ca5a92245193b036
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 40388
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-53d00a3eb137"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-53d00a3eb137.txt

## Output excerpt

#[cfg(test)]
mod tests_read_strict {
    use super::{read_strict, LedgerError};
    use serde_json::{Value, from_str};
    use std::collections::HashMap;
    use std::env;
    use std::fs::{self, OpenOptions};
    use std::io::Write;

    type Map = HashMap<String, Value>;

    fn with_temp_dir<F>(f: F)
    where
        F: FnOnce(),
    {
        let orig = env::current_dir().expect("failed to get cwd");
        let temp = env::temp_dir().join(format!(
            "test_read_strict_{}",
            std::process::id()
        ));
        fs::create_dir_all(&temp).expect("create temp dir");
        env::set_current_dir(&temp).expect("set cwd");
        f();
        env::set_current_dir(&orig).expect("restore cwd");
        let _ = fs::remove_dir_all(&temp);
    }

    #[test]
    fn read_strict_returns_empty_when_file_missing() {
        with_temp_dir(|| {
            assert_eq!(read_strict().unwrap(), Vec::<Map>::new());
        });
    }

    #[test]
    fn read_strict_reads_single_valid_entry() {
        with_temp_dir(|| {
            let mut file = OpenOptions::new()
                .create(true)
                .write(true)
                .truncate(true)
                .open("ledger.jsonl")
                .expect("create ledger file");
            let entry: Map = [("schema".to_string(), Value::Number(1.into()))]
                .into_iter()
                .collect();
            writel!(file, "{}", serde_json::to_string(&entry).unwrap())
                .expect("write entry");
            drop(file);

            let result = read_strict().expect("read_strict succeeded");
            assert_eq!(result.len(), 1);
            assert_eq!(result[0].get("schema"), Some(&Value::Number(1.into())));
        });
    }

    #[test]
    fn read_strict_skips_blank_lines_and_whitespace() {
        with_temp_dir(|| {
            let mut file = OpenOptions::new()
                .create(true)
                .write(true)
                .truncate(true)
                .open("ledger.jsonl")
                .expect("create ledger file");
            let entry1: Map = [("schema".to_string(), Value::Number(1.into()))]
                .into_iter()
                .collect();
            let entry2: Map = [("schema".to_string(), Value::Number(1.into()))]
                .into_iter()
                .collect();
            writel!(file, "\n  \n{}", serde_json::to_string(&entry1).unwrap())
                .expect("write blank lines and entry1");
            writel!(file, "\n{}
