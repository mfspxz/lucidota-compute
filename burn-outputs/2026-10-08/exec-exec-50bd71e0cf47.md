# Burn execution exec-50bd71e0cf47

- ts: 2026-10-08T21:18:23Z
- lane: nvidia
- task_id: task-88aca75ae9df
- kind: testgen_rs (round 18)
- objective: generate 6 unit tests for append in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2fbd5a84166cd6f1
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20904
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-50bd71e0cf47"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-50bd71e0cf47.txt

## Output excerpt

#[cfg(test)]
mod tests_append {
    use super::*;
    use serde_json::{json, Map, Value};
    use std::env;
    use std::fs;
    use std::io::Write;

    fn with_temp_ledger<F>(mut f: F)
    where
        F: FnMut(),
    {
        let temp_dir = env::temp_dir();
        let dir = temp_dir.join(format!("ledger_test_{}", std::process::id()));
        fs::create_dir_all(&dir).unwrap();
        let ledger_path = dir.join("ledger.log");
        env::set_var("LEDGER_PATH", ledger_path.to_string_lossy().as_ref());
        f();
        let _ = fs::remove_dir_all(dir);
        env::remove_var("LEDGER_PATH");
    }

    #[test]
    fn test_append_genesis() {
        with_temp_ledger(|| {
            let mut e = Map::new();
            e.insert("foo".into(), Value::String("bar".into()));
            assert!(append(e).is_ok());
            let content = fs::read_to_string(env::var
