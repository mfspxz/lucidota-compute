# Burn execution exec-4d319da3a032

- ts: 2026-10-08T20:37:22Z
- lane: nvidia
- task_id: task-ea5fb88419ad
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for cmd_add_principle in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 39a3fc78d7688b66
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18992
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4d319da3a032"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4d319da3a032.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_add_principle {
    use super::*;
    use std::collections::BTreeMap;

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
        kv.insert("severity".into(), "advisory".into());
        assert_eq!(cmd_add_principle(&kv), ExitCode::SUCCESS);
    }

    #[test]
    fn test_happy_path_severity_boundary() {
        for severity in &["advisory", "required", "non_negotiable"] {
            let mut kv = BTreeMap::new();
            kv.insert("id".into(), "p".into());
            kv.insert("statement".into(), "s".into());
            kv.insert("scope".into(), "sc".into());
            kv.insert("authority".into(), "auth".into());
            kv.insert("enforcement_point".into(), "ep".into());
            kv.insert("violation_behavior".into(), "vb".into());
            kv.insert("evidence_method".into(), "em".into());
            kv.insert("severity".into(), (*severity).into());
            assert_eq!(cmd_add_principle(&kv), ExitCode::SUCCESS,
                "severity {} should be accepted", severity);
        }
    }

    #[test]
    fn test_statement_overrides_text() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "p2".into());
        kv.insert("statement".into(), "winner".into());
        kv.insert("text".into(), "loser".into());
        kv.insert("scope".into(), "s".into());
        kv.insert("authority".into(), "a".into());
        kv.insert("enforcement_point".into(), "ep".into());
        kv.insert("violation_behavior".into(), "vb".into());
        kv.insert("evidence_method".into(), "em".into());
        kv.insert("severity".into(), "advisory".into());
        // Should succeed; the function uses statement over text internally.
        assert_eq!(cmd_add_principle(&kv), ExitCode::SUCCESS);
    }

    #[test]
    fn test_error_missing_id() {
        let mut kv = BTreeMap::new();
        kv.insert("statement".into(), "s".into());
        kv.insert("scope".into(), "sc".into());
        kv.insert("authority".into(), "a".into());
        kv.insert("enforcement_point".into(), "ep".into());
        kv.insert("violation_behavior".into(), "vb".into());
        kv.insert("evidence_method".into(), "em".into());
        kv.insert("severity".into(), "advisory".into());
        assert_eq!(cmd_add_principle(&kv), ExitCode::from(2));
    }

    #[test]
    fn test_error_unknown_key() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "p".into());
        kv.insert("statement".into(), "s".into());
        kv.insert("scope".into(), "sc".into());
        kv.insert("authority".into
