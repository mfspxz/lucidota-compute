# Burn execution exec-4cb320233acd

- ts: 2026-10-08T20:53:37Z
- lane: nvidia
- task_id: task-2e0a363810e1
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for canon_dir in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 819fff4340345feb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21283
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4cb320233acd"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4cb320233acd.txt

## Output excerpt

#[cfg(test)]
mod tests_canon_dir {
    use super::canon_dir;
    use std::env;
    use std::ffi::OsString;
    use std::path::PathBuf;

    #[test]
    fn test_canon_dir_default() {
        env::remove_var("CANON_DIR");
        assert_eq!(canon_dir(), PathBuf::from("/home/hatch/workspace/canon"));
    }

   
