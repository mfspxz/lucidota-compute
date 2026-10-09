# Burn execution exec-de43fbe0d074

- ts: 2026-10-08T20:13:39Z
- lane: nvidia
- task_id: task-f19a66ae3acb
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for cmd_add_principle in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9a5fe38de18ac2e5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25063
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-de43fbe0d074"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-de43fbe0d074.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_add_principle {
    use super::*;
    use std::collections::BTreeMap;
    use serde_json::{Map, json};
    use std::process::ExitCode;

    #[test]
    fn happy_path_minimal() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "p1".to_string());
        kv.insert("statement".to_string(), "Do X".to_string());
        kv.insert("scope".to_string(), "global".to_string());
        kv.insert("authority".to_string(), "org".to_string());
        kv.insert("enforcement_point".to_string(), "api".to_string());
        kv.insert("violation_behavior".to_string(), "log".to_string());
        kv.insert("evidence_method".to_string(), "audit".to_string());
        kv.insert("severity".to_string(), "required".to_string
