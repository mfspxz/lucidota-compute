# Burn execution exec-70a2f325404a

- ts: 2026-10-08T20:37:16Z
- lane: nvidia
- task_id: task-ce21943a5683
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for reject_unknown in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4a81d375ff3d18b9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16125
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-70a2f325404a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-70a2f325404a.txt

## Output excerpt

Internal reasoning: Need to write six unit tests for reject_unknown. Three happy-path: empty map, map with only known keys, map with known keys plus extra known keys (boundary). Two error-path: single unknown key, multiple unknown keys. One adversarial: large number of unknown keys and keys with subtle variations (case, spaces) to ensure no panic and correct error. Use super::reject_unknown and super::ExitCode. Assert Ok(()) for success, Err(ExitCode::from(2)) for failure. No extra imports needed beyond std and crate items.

[Test module code]

```rust
#[cfg(test)]
mod tests_reject_unknown {
    use super::{reject_unknown, ExitCode};

    #[test]
    fn happy_path_empty() {
        let kv = std::collections::BTreeMap::new();
        let known: &[&str] = &[];
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }

    #[test]
    fn happy_path_only_known() {
        let mut kv = std::collections::BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        kv.insert("statement".to_string(), "S".to_string());
        let known = &[
            "id",
            "statement",
            "scope",
            "authority",
            "enforcement_point",
            "violation_behavior",
            "evidence_method",
            "severity",
            "rationale",
            "rfc_ref",
            "supersedes",
        ];
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }

    #[test]
    fn happy_path_boundary_known_with_extra() {
        let mut kv = std::collections::BTreeMap::new();
        kv.insert("id".to_string(), "".to_string());
        kv.insert("statement".to_string(), "".to_string());
        kv.insert("scope".to_string(), "".to_string());
        kv.insert("authority".to_string(), "".to_string());
        kv.insert("enforcement_point".to_string(), "".to_string());
        kv.insert("violation_behavior".to_string(), "".to_string());
        kv.insert("evidence_method".to_string(), "".to_string());
        kv.insert("severity".to_string(), "advisory".to_string());
        // extra known key that is allowed but not required
        kv.insert "rationale".to_string(), "test".to_string();
        let known = &[
            "id",
            "statement",
            "scope",
            "authority",
            "enforcement_point",
            "violation_behavior",
            "evidence_method",
            "severity",
            "rationale",
            "rfc_ref",
            "supersedes",
        ];
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }

    #[test]
    fn error_path_single_unknown() {
        let mut kv = std::collections::BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        kv.insert("unknown".to_string(), "x".to_string());
        let known = &["id"];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }

    #[test]
    fn error_path_multiple_unknown() {
        let mut kv = std::collections::BTreeMap::new();
        kv.insert
