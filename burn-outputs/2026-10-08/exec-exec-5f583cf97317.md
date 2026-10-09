# Burn execution exec-5f583cf97317

- ts: 2026-10-08T20:50:14Z
- lane: nvidia
- task_id: task-2eda49f6473b
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for cmd_add_principle in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0ef781345ef4be44
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16404
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5f583cf97317"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5f583cf97317.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_add_principle {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn happy_path_minimal_fields() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "p1".into());
        kv.insert("statement".into(), "Do X".into());
        kv.insert("scope".into(), "global".into());
        kv.insert("authority".into(), "org".into());
        kv.insert("enforcement_point".into(), "api".into());
        kv.insert("violation_behavior".into(), "log".into());
        kv.insert("evidence_method".into(), "audit".into());
        kv.insert("severity".into(), "advisory".into());
        assert_eq!(cmd_add_principle(&kv), ExitCode::success());
    }

    #[test]
    fn happy_path_statement_wins_over_text() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "p2".into());
        kv.insert("statement".into(), "Winning statement".into());
        kv.insert("text".into(), "Losing text".into());
        kv.insert("scope".into(), "local".into());
        kv.insert("authority".into(), "team".into());
        kv.insert("enforcement_point".into(), "cli".into());
        kv.insert("violation_behavior".into(), "fail".into());
        kv.insert("evidence_method".into(), "test".into());
        kv.insert("severity".into(), "required".into());
        assert_eq!(cmd_add_principle(&kv), ExitCode::success());
    }

    #[test]
    fn happy_path_all_severity_values() {
        for sev in &["advisory", "required", "non_negotiable"] {
            let mut kv = BTreeMap::new();
            kv.insert("id".into(), "p3".into());
            kv.insert("statement".into(), "Severity test".into());
            kv.insert("scope".into(), "test".into());
            kv.insert("authority".into(), "test".into());
            kv.insert("enforcement_point".into(), "test".into());
            kv.insert("violation_behavior".into(), "test".into());
            kv.insert("evidence_method".into(), "test".into());
            kv.insert("severity".into(), (*sev).into());
            assert_eq!(cmd_add_principle(&kv), ExitCode::success(), "severity={}", sev);
        }
    }

    #[test]
    fn error_path_unknown_key() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "p4".into());
        kv.insert("statement".into(), "Stmt".into());
        kv.insert("scope".into(), "s".into());
        kv.insert("authority".into(), "a".into());
        kv.insert("enforcement_point".into(), "ep".into());
        kv.insert("violation_behavior".into(), "vb".into());
        kv.insert("evidence_method".into(), "em".into());
        kv.insert("severity".into(), "advisory".into());
        kv.insert("extra".into(), "should fail".into());
        assert_ne!(cmd_add_principle(&kv), ExitCode::success());
    }

    #[test]
    fn error_path_missing_required_field() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "p5".into());
        kv.insert("statement".into(), "Stmt".into());
        kv.insert("scope".
