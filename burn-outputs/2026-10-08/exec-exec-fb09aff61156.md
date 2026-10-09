# Burn execution exec-fb09aff61156

- ts: 2026-10-08T21:00:05Z
- lane: nvidia
- task_id: task-2df9cf767051
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for cmd_add_principle in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 39b63c5303dbc0ae
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20793
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fb09aff61156"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fb09aff61156.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_add_principle {
    use super::*;
    use std::collections::BTreeMap;
    use std::process::ExitCode;

    #[test]
    fn test_add_principle_minimal() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "p1".to_string());
        kv.insert("statement".to_string(), "Do X".to_string());
        kv.insert("scope".to_string(), "global".to_string());
        kv.insert("authority".to_string(), "org".to_string());
        kv.insert("enforcement_point".to_string(), "api".to_string());
        kv.insert("violation_behavior".to_string(), "log".to_string());
        kv.insert("evidence_method".to_string(), "audit".to_string());
        kv.insert("severity".to_string(), "advisory".to_string());
        assert_eq!(cmd_add_principle(&kv), ExitCode::success());
    }

    #[test]
    fn test_add_principle_with_optional_fields() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "p2".to_string());
        kv.insert("statement".to_string(), "Do Y".to_string());
        kv.insert("scope".to_string(), "module".to_string());
        kv.insert("authority".to_string(), "team".to_string());
        kv.insert("enforcement_point".to_string(), "gateway".to_string());
        kv.insert("violation_behavior".to_string(), "reject".to_string());
        kv.insert("evidence_method".to_string(), "scan".to_string());
        kv.insert("severity".to_string(), "required".to_string());
        kv.insert("status".to_string(), "draft".to_string());
        kv.insert("rationale".to_string(), "Because".to_string());
        kv.insert("rfc_ref".to_string(), "RFC123".to_string());
        kv.insert("supersedes".to_string(), "p1".to_string());
        assert_eq!(cmd_add_principle(&kv), ExitCode::success());
    }

    #[test]
    fn test_add_principle_text_alias() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "p3".to_string());
        kv.insert("text".to_string(), "From text".to_string());
        kv.insert("statement".to_string(), "Should be ignored".to_string());
        kv.insert("scope".to_string(), "test".to_string());
        kv.insert("authority
