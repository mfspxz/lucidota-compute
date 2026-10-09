# Burn execution exec-804113d7c0a9

- ts: 2026-10-08T20:27:33Z
- lane: nvidia
- task_id: task-01e71fe705be
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for cmd_add_principle in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c2041c0164773ef1
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13167
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-804113d7c0a9"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-804113d7c0a9.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_add_principle {
    use super::*;
    use std::collections::BTreeMap;
    use std::process::ExitCode;

    #[test]
    fn happy_path_all_fields_present() {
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
    fn happy_path_statement_overrides_text() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "p2".into());
        kv.insert("statement".into(), "Win".into());
        kv.insert("text".into(), "Lose".into()); // should be ignored
        kv.insert("scope".into(), "s".into());
        kv.insert("authority".into(), "a".into());
        kv.insert("enforcement_point".into(), "ep".into());
        kv.insert("violation_behavior".into(), "vb".into());
        kv.insert("evidence_method".into(), "em".into());
        kv.insert("severity".into(), "advisory".into());
        assert_eq!(cmd_add_principle(&kv), ExitCode::success());
    }

    #[test]
    fn happy_path_boundary_severity_values() {
        for sev in &["advisory", "required", "non_negotiable"] {
            let mut kv = BTreeMap::new();
            kv.insert("id".into(), "id".into());
            kv.insert("statement".into(), "stmt".into());
            kv.insert("scope".into(), "sc".into());
            kv.insert("authority".into(), "au".into());
            kv.insert("enforcement_point".into(), "ep".into());
            kv.insert("violation_behavior".into(), "vb".into());
            kv.insert("evidence_method".into(), "em".into());
            kv.insert("severity".into(), (*sev).into());
            assert_eq!(cmd_add_principle(&kv), ExitCode::success(),
                "severity {} should be accepted", sev);
        }
    }

    #[test]
    fn error_path_missing_required_field() {
        let mut kv = BTreeMap::new();
        kv.insert("statement".into(), "s".into());
        kv.insert("scope".into(), "sc".into());
        kv.insert("authority".into(), "au".into());
        kv.insert("enforcement_point".into(), "ep".into());
        kv.insert("violation_behavior".into(), "vb".into());
        kv.insert("evidence_method".into(), "em".into());
        kv.insert("severity".into(), "required".into());
        // id missing intentionally
        assert_eq!(cmd_add_principle(&kv), ExitCode::from(2));
    }

    #[test]
    fn error_path_unknown_key_rejected() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "i".into());
        kv.insert("statement".into(), "st".into());
        kv.insert("scope".into(), "sc".into(
