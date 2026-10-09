# Burn execution exec-b52994fb6612

- ts: 2026-10-08T21:12:13Z
- lane: nvidia
- task_id: task-512976142dc2
- kind: testgen_rs (round 16)
- objective: generate 6 unit tests for cmd_claim in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b661b5efa593b21a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 30670
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b52994fb6612"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b52994fb6612.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_cmd_claim {
    use super::{cmd_claim, ExitCode, load};
    use std::collections::BTreeMap;
    use std::env;
    use std::fs;
    use tempfile::NamedTempFile;

    fn with_ledger<F>(mut f: F)
    where
        F: FnMut(&NamedTempFile),
    {
        let tmp = NamedTempFile::new().expect("temp file");
        let path = tmp.path().to_string_lossy();
        env::set_var("LEDGER_PATH", &path);
        fs::File::create(tmp.path()).expect("create ledger");
        f(&tmp);
        if let Ok(old) = env::var("LEDGER_PATH") {
            env::set_var("LEDGER_PATH", old);
        } else {
            env::remove_var("LEDGER_PATH");
        }
    }

    #[test]
    fn happy_path_claim_success() {
        with_ledger(|_| {
            let mut kv = BTreeMap::new();
            kv.insert
