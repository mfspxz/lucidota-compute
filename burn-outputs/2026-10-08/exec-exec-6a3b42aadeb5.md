# Burn execution exec-6a3b42aadeb5

- ts: 2026-10-08T20:53:33Z
- lane: nvidia
- task_id: task-3495075d3a8e
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for cmd_add_principle in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 77977776d398b351
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21648
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6a3b42aadeb5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6a3b42aadeb5.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_add_principle {
    use super::*;
    use std::collections::BTreeMap;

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
    fn happy_path_with_text_alias() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "p2".to_string());
        kv.insert("text".to_string(), "Do Y via text".to_string());
        kv.insert("scope".to_string(), "local".to_string());
        kv.insert("authority".to_string(), "team".to_string());
        kv.insert("enforcement_point".to_string(), "cli".to_string());
        kv.insert("violation_behavior".to_string(), "fail".to_string());
        kv.insert("evidence_method".to_string(), "test".to_string());
        kv.insert("severity".to_string(), "advisory".to_string());
        assert_eq!(cmd_add_principle(&kv), ExitCode::from(0));
    }

    #[test]
    fn boundary_severity_values() {
        for sev in &["advisory", "required", "non_negotiable"] {
            let mut kv = BTreeMap::new();
            kv.insert("id".to_string(), "p3".to_string());
            kv.insert("statement".to_string(), "Stmt".to_string());
            kv.insert("scope".to_string(), "scope".to_string());
            kv.insert("authority".to_string(), "auth".to_string());
            kv.insert("enforcement_point".to_string(), "ep".to_string());
            kv.insert("violation_behavior".to_string(), "vb".to_string());
            kv.insert("evidence_method".to_string(), "em".to_string());
            kv.insert("severity".to_string(), (*sev).to_string());
            assert_eq!(cmd_add_principle(&kv), ExitCode::from(0), "severity {}", sev);
        }
    }

    #[test]
    fn error_missing_field() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "p4".to_string());
        kv.insert("scope".to_string(), "s".to_string());
        kv.insert("authority".to_string(), "a".to_string());
        kv.insert("enforcement_point".to_string(), "ep".to_string());
        kv.insert("violation_behavior".to_string(), "vb".to_string());
        kv.insert("evidence_method".to_string(), "em".to_string());
        kv.insert("severity".to_string(), "required".to_string());
        assert_eq!(cmd_add_principle(&kv), ExitCode::from(2));
    }

    #[test]
    fn error_unknown_key() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "p5".to_string());
