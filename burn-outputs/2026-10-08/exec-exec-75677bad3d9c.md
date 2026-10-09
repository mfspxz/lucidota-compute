# Burn execution exec-75677bad3d9c

- ts: 2026-10-08T21:03:21Z
- lane: nvidia
- task_id: task-434a5a025c6a
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for cmd_add_principle in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 39836d34c4d389d7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19247
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-75677bad3d9c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-75677bad3d9c.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_add_principle {
    use super::*;
    use std::collections::BTreeMap;
    use serde_json::{Map, Value};

    fn success() -> ExitCode {
        ExitCode::from(0)
    }

    #[test]
    fn test_happy_path_all_fields() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "p1".into());
        kv.insert("statement".into(), "Principle one".into());
        kv.insert("scope".into(), "global".into());
        kv.insert("authority".into(), "org".into());
        kv.insert("enforcement_point".into(), "api".into());
        kv.insert("violation_behavior".into(), "log".into());
        kv.insert("evidence_method".into(), "audit".into());
        kv.insert("severity".into(), "advisory".into());
        kv.insert("status".into(), "draft".into());
        kv.insert("rationale".into(), "because".into());
        kv.insert("rfc_ref".into(), "RFC123".into());
        kv.insert("supersedes".into(), "p0".into());
        assert_eq!(cmd_add_principle(&kv), success());
    }

    #[test]
    fn test_statement_wins_over_text() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "p2".into());
        kv.insert("statement".into(), "Statement wins".into());
        kv.insert("text".into(), "Text ignored".into());
        kv.insert("scope".into(), "s".into());
        kv.insert("authority".into(), "a".into());
        kv.insert("enforcement_point".into(), "ep".into());
        kv.insert("violation_behavior".into(), "vb".into());
        kv.insert("evidence_method".into(), "em".into());
        kv.insert("severity".into(), "advisory".into());
        assert_eq!(cmd_add_principle(&kv), success());
    }

    #[test]
    fn test_boundary_optional_fields_empty() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "p3".into());
        kv.insert("statement".into(), "Stmt".into());
        kv.insert("scope".into(), "sc".into());
        kv.insert("authority".into(), "au".into());
        kv.insert("enforcement_point".into(), "ep".into());
        kv.insert("violation_behavior".into(), "vb".into());
        kv.insert("evidence_method".into(), "em".into());
        kv.insert("severity".into(), "required".into());
        // optional fields left absent
        assert_eq!(cmd_add_principle(&kv), success());
    }

    #[test]
    fn test_missing_required_field() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "p4".into());
        kv.insert("statement".into(), "Stmt".into());
        kv.insert("scope".into(), "sc".into());
        kv.insert("authority".into(), "au".into());
        kv.insert("enforcement_point".into(), "ep".into());
        kv.insert("violation_behavior".into(), "vb".into());
        // evidence_method missing
        kv.insert("evidence_method".into(), "".into());
        kv.insert("severity".into(), "advisory".into());
        assert_eq!(cmd_add_principle(&kv), ExitCode::from(2));
    }

    #[test]
    fn test_unknown_key_rejected() {
        let mut kv = B
