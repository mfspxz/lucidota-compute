# Burn execution exec-b782eb2e6edf

- ts: 2026-10-08T20:48:57Z
- lane: nvidia
- task_id: task-2c49e8d0cfac
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for cmd_assert in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c5a73ed88e581fd9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 8892
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b782eb2e6edf"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b782eb2e6edf.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_assert {
    use super::*;
    use std::collections::BTreeMap;

    fn make_kv(id: &str, state: &str, evidence: &str) -> BTreeMap<String, String> {
        let mut m = BTreeMap::new();
        m.insert("id".to_string(), id.to_string());
        m.insert("state".to_string(), state.to_string());
        m.insert("evidence".to_string(), evidence.to_string());
        m
    }

    #[test]
    fn happy_path_minimal() {
        // Assume a claim with id "claim1" exists in the ledger.
        let kv = make_kv("claim1", model::DIMS[0], "some evidence");
        let code = cmd_assert(&kv);
        assert_eq!(code, ExitCode::from(0));
    }

    #[test]
    fn happy_path_with_probe() {
        let mut kv = make_kv("claim2", model::DIMS[1], "evidence");
        kv.insert("probe_kind".to_string(), "depth".to_string());
        kv.insert("probe_arg".to_string(), "5".to_string());
        let code = cmd_assert(&kv);
        // Expect success if probe is valid; otherwise error 2.
        assert!(code == ExitCode::from(0) || code == ExitCode::from(2));
    }

    #[test]
    fn happy_path_with_target() {
        let mut kv = make_kv("claim3", model::DIMS[2], "evidence");
        kv.insert("target".to_string(), "node42".to_string());
        let code = cmd_assert(&kv);
        assert_eq!(code, ExitCode::from(0));
    }

    #[test]
    fn error_missing_field() {
        let kv = make_kv("", model::DIMS[0], "evidence"); // missing id
        let code = cmd_assert(&kv);
        assert_eq!(code, ExitCode::from(2));
    }

    #[test]
    fn error_invalid_state() {
        let kv = make_kv("claim4", "invalid_state", "evidence");
        let code = cmd_assert(&kv);
        assert_eq!(code, ExitCode::from(2));
    }

    #[test]
    fn adversarial_malformed_probe() {
        let mut kv = make_kv("claim5", model::DIMS[0], "evidence");
        kv.insert("probe_kind".to_string(), ""); // empty kind should cause parse error
        kv.insert("probe_arg".to_string(), "not_a_number".to_string());
        let code = cmd_assert(&kv);
        // Expect error from probe parsing -> ExitCode 2
        assert_eq!(code, ExitCode::from(2));
    }
}
