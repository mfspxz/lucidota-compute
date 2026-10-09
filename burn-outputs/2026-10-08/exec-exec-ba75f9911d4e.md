# Burn execution exec-ba75f9911d4e

- ts: 2026-10-08T20:56:54Z
- lane: nvidia
- task_id: task-85e6a5ab9b1b
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for cmd_add_principle in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4e1928134df5a456
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20991
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ba75f9911d4e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ba75f9911d4e.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_add_principle {
    use super::*;
    use std::collections::BTreeMap;
    use std::process::ExitCode;

    #[test]
    fn happy_path_minimal() {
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
    fn statement_overrides_text() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "p2".into());
        kv.insert("statement".into(), "stmt".into());
        kv.insert("text".into(), "ignored".into());
        kv.insert("scope".into(), "s".into());
        kv.insert("authority".into(), "a".into());
        kv.insert("enforcement_point".into(), "ep".into());
        kv.insert("violation_behavior".into(), "vb".into());
        kv.insert("evidence_method".into(), "em".into());
        kv.insert("severity".into(), "advisory".into());
        assert_eq!(cmd_add_principle(&kv), ExitCode::SUCCESS);
    }

    #[test]
    fn boundary_severity_enum() {
        for &severity in &["advisory", "required", "non_negotiable"] {
            let mut kv = BTreeMap::new();
            kv.insert("id".into(), "p".into());
            kv.insert("statement".into(), "stmt".into());
            kv.insert("scope".into(), "s".into());
            kv.insert("authority".into(), "a".into());
            kv.insert("enforcement_point".into(), "ep".into());
            kv.insert("violation_behavior".into(), "vb".into());
            kv.insert("evidence_method".into(), "em".into());
            kv.insert("severity".into(), severity.into());
            assert_eq!(cmd_add_principle(&kv), ExitCode::SUCCESS, "severity={}", severity);
        }
    }

    #[test]
    fn error_unknown_key() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "p3".into());
        kv.insert("statement".into(), "stmt".into());
        kv.insert("scope".into(), "s".into());
        kv.insert("authority".into(), "a".into());
        kv.insert("enforcement_point".into(), "ep".into());
        kv.insert("violation_behavior".into(), "vb".into());
        kv.insert("evidence_method".into(), "em".into());
        kv.insert("severity".into(), "required".
