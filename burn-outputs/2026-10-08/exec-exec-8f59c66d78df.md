# Burn execution exec-8f59c66d78df

- ts: 2026-10-08T20:43:54Z
- lane: nvidia
- task_id: task-82df6202ad27
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for cmd_add_principle in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4ee1ec4f001205ec
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24760
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8f59c66d78df"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8f59c66d78df.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_add_principle {
    use super::cmd_add_principle;
    use std::collections::BTreeMap;
    use std::process::ExitCode;

    #[test]
    fn test_happy_path_minimal() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "p1".into());
        kv.insert("statement".into(), "Do X".into());
        kv.insert("scope".into(), "global".into());
        kv.insert("authority".into(), "org".into());
        kv.insert("enforcement_point".into(), "api".into());
        kv.insert("violation_behavior".into(), "log".into());
        kv.insert("evidence_method".into(), "audit".into());
        kv.insert("severity".into(), "required".into());
        assert_eq!(cmd_add_principle(&kv), ExitCode::SUCCESS);
    }

    #[test]
    fn test_happy_path_statement_overrides_text() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "p2".into());
        kv.insert("text".into(), "legacy".into());
        kv.insert("statement".into(), "override".into()); // statement wins
        kv.insert("scope".into(), "s".into());
        kv.insert("authority".into(), "a".into());
        kv.insert("enforcement_point".into(), "ep".into());
        kv.insert("violation_behavior".into(), "vb".into());
        kv.insert("evidence_method".into(), "em".into());
        kv.insert("severity".into(), "advisory".into());
        assert_eq!(cmd_add_principle(&kv), ExitCode::SUCCESS);
    }

    #[test]
    fn test_boundary_missing_severity() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "p3".into());
        kv.insert("statement".into(), "stmt".into());
        kv.insert("scope".into(), "sc".into());
        kv.insert("authority".into(), "au".into());
        kv.insert("enforcement_point".into(), "ep".into());
        kv.insert("violation_behavior".into(), "vb".into());
        kv.insert("evidence_method".into(), "em".into());
        // severity omitted -> treated as empty
        assert_eq!(cmd_add_principle(&kv), ExitCode::from(2));
    }

    #[test]
    fn test_error_path_unknown_key() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into
