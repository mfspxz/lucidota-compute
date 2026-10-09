# Burn execution exec-4dd08089e240

- ts: 2026-10-08T20:47:44Z
- lane: nvidia
- task_id: task-897441597a76
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for cmd_add_principle in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: cb816679f0b85e36
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 61163
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4dd08089e240"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4dd08089e240.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_add_principle {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn test_happy_path_all_fields() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "p1".into());
        kv.insert("statement".into(), "Do X".into());
        kv.insert("scope".into(), "global".into());
        kv.insert("authority".into(), "org".into());
        kv.insert("enforcement_point".into(), "api".into());
        kv.insert("violation_behavior".into(), "log".into());
        kv.insert("evidence_method".into(), "audit".into());
        kv.insert("severity".into(), "required".into());
        assert_eq!(cmd_add_principle(&kv), ExitCode::success());
    }

    #[test]
    fn test_happy_path_text_alias() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "p2".into());
        kv.insert("text".into(), "Do Y".into());
        kv.insert("scope".into(), "scope".into());
        kv.insert("authority".into(), "auth".into());
        kv.insert("enforcement_point".into(), "ep".into());
        kv.insert("violation_behavior".into(), "vb".into());
        kv.insert("evidence_method".into(), "em".into());
        kv.insert("severity".into(), "advisory".into());
        assert_eq!(cmd_add_principle(&kv), ExitCode::success());
    }

    #[test]
    fn test_boundary_statement_overrides_text() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "p3".into());
        kv.insert("statement".into(), "Stmt wins".into());
        kv.insert("text".into(), "Text ignored".into());
        kv.insert("scope".into(), "s".into());
        kv.insert("authority".into(), "a".into());
        kv.insert("enforcement_point".into(), "ep".into());
        kv.insert("violation_behavior".into(), "vb".into());
        kv.insert("evidence_method".into(), "em".into());
        kv.insert("severity".into(), "required".into());
        assert_eq!(cmd_add_principle(&kv), ExitCode::success());
    }

    #[test]
    fn test_error_missing_field() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "p4".into());
        kv.insert("scope".into(), "s".into());
        kv.insert("authority".into(), "a".into());
        kv.insert("enforcement_point".into(), "ep".into());
        kv.insert("violation_behavior".into(), "vb".into());
        kv.insert("evidence_method".into(), "em".into());
        kv.insert("severity".into(), "required".into());
        assert_eq!(cmd_add_principle(&kv), ExitCode::from(2));
    }

    #[test]
    fn test_error_unknown_key() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "p5".into());
        kv.insert("statement".into(), "stmt".into());
        kv.insert("scope".into(), "s".into());
        kv.insert("authority".into(), "a".into());
        kv.insert("enforcement_point".into(), "ep".into());
        kv.insert("violation_behavior".into(), "vb".into());
        kv.insert("evidence_method".into(), "em".into());
        kv.insert("severity".into(), "re
