# Burn execution exec-34185b896ace

- ts: 2026-10-08T20:55:25Z
- lane: nvidia
- task_id: task-32b707383c5f
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for read_strict in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f2cd9a4740f86797
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24548
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-34185b896ace"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-34185b896ace.txt

## Output excerpt

#[cfg(test)]
mod tests_read_strict {
    use super::*;
    use serde_json::{Value, Map};
    use std::env;
    use std::fs::{self, File};
    use std::io::Write;
    use std::path::PathBuf;
    use std::time::{SystemTime, UNIX_EPOCH};

    fn temp_path() -> PathBuf {
        let mut p = env::temp_dir();
        let ns = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .expect("time")
            .as_nanos();
        p.push(format!("ledger_test_{}.jsonl", ns));
        p
    }

    fn with_ledger_path<F, R>(path: &PathBuf, f: F) -> R
    where
        F: FnOnce() -> R,
    {
        let prev = env::var_os("LEDGER_PATH");
        env
