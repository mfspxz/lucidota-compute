# Burn execution exec-81c81aabf89c

- ts: 2026-10-08T20:34:11Z
- lane: nvidia
- task_id: task-cbd17bce7756
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for cmd_add_principle in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a2ed24a0695036dd
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23472
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-81c81aabf89c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-81c81aabf89c.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_add_principle {
    use super::*;
    use std::collections::BTreeMap;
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
        kv.insert("severity".to_string(), "required".to_string());
        assert_eq!(cmd_add_principle(&kv), ExitCode::from(0));
    }

    #[test]
    fn happy_path_text_alias() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "p2".to_string());
        kv.insert("text".to_string(), "Via text".to_string());
        kv.insert("scope".to_string(), "local".to_string());
        kv.insert("authority".to_string(), "team".to_string());
        kv.insert("enforcement_point".to_string(), "cli".to_string());
        kv.insert("violation_behavior".to_string(), "alert".to_string());
        kv.insert("evidence_method".to_string(), "review".to_string());
        kv.insert("severity".to_string(), "advisory".to_string());
        assert_eq!(cmd_add_principle(&kv), ExitCode::from(0));
        // statement wins over text when both present
        let mut kv2 = kv.clone();
        kv2.insert("statement".to_string(), "Overridden".to_string());
        assert_eq!(cmd_add_principle(&kv2), ExitCode::from(0));
    }

    #[test]
    fn happy_path_severity_values() {
        for sev in &["advisory", "required", "non
