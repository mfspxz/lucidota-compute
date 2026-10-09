# Burn execution exec-f0fa040efda5

- ts: 2026-10-08T20:12:40Z
- lane: nvidia
- task_id: task-acb60aebe724
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for cmd_status in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d8afa5a3f0934a36
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 34623
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f0fa040efda5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f0fa040efda5.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_status {
    use super::*;
    use std::collections::BTreeMap;
    use std::env;
    use std::fs;
    use std::process::ExitCode;
    use std::time::SystemTime;

    fn make_ledger(content: &str) {
        let tmp = env::temp_dir();
        let dir = tmp.join(format!(
            "ledger_test_{}",
            SystemTime::now()
                .duration_since(SystemTime::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        fs::create_dir_all(&dir).expect("create temp dir");
        let ledger_path = dir.join("ledger.json");
        fs::write(&ledger_path, content).expect("write ledger");
        env::set_var(
            "LEDGER_PATH",
            ledger_path.to_str().expect("ledger path utf8"),
        );

