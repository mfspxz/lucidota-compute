# Burn execution exec-839341be072f

- ts: 2026-10-08T21:11:36Z
- lane: nvidia
- task_id: task-83eeee754a2f
- kind: testgen_rs (round 16)
- objective: generate 6 unit tests for read_key in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1ae88e50b4f0d287
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24217
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-839341be072f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-839341be072f.txt

## Output excerpt

#[cfg(test)]
mod tests_read_key {
    use super::*;
    use std::fs;

    fn test_key<F>(content: &str, mut f: F)
    where
        F: FnMut() -> Result<[u8; 32], String>,
    {
        let path = sig_key_path();
        if let Some(parent) = path.parent() {
            let _ = fs::create_dir_all(parent);
        }
        let _ = fs::write(&path, content);
        let result = f();
        let _ = fs::remove_file(&path);
        match result {
            Ok(v) => v,
            Err
