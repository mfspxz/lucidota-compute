# Burn execution exec-b056bedd078c

- ts: 2026-10-08T20:23:22Z
- lane: nvidia
- task_id: task-5e1211e2e17a
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for cmd_assert in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8eda7c19fb3ca2a6
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23140
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b056bedd078c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b056bedd078c.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_assert {
    use super::*;
    use std::collections::BTreeMap;

    fn base_kv(id: &str, state: &str, evidence: &str) -> BTreeMap<String, String> {
        let mut m = BTreeMap::new();
        m.insert("id".to_string(), id.to_string());
        m.insert("state".to_string(), state.to_string());
        m.insert("evidence".to_string(), evidence.to_string());
        m
    }

    #[test]
    fn missing_id_returns_error_code_2() {
        let kv = base_kv("", "proven", "evidence");
        assert_eq!(cmd_assert(&kv), ExitCode::from(2));
    }

    #[test]
    fn missing_state_returns_error_code_2() {
        let kv = base_kv("id01", "", "evidence");
        assert_eq!(cmd_assert(&kv), ExitCode::from(2));
    }

    #[test]
    fn missing_evidence_returns_error_code_2() {
        let kv = base_kv("id01", "proven", "");
        assert_eq!(cmd_assert(&kv), ExitCode::from(2));
    }

    #[test]
    fn invalid_state_returns_error_code_2() {
        let kv = base_kv("id01", "invalid_state", "evidence");
        assert_eq!(cmd_assert(&kv), ExitCode::from(2));
    }

    #[test]
    fn orphan_assertion_returns_error_code_4() {
        // Assuming `load()` returns no entries, making any id orphan.
        let kv = base_kv("orphan_id", "proven", "evidence");
        assert_eq!(cmd_assert(&kv), ExitCode::from(4));
    }

    #[test]
    fn happy_path_with_valid_probe_and_target() {
        let mut kv = base_kv("valid_id", "proven", "evidence");
        kv.insert("probe_kind".to_string(), "test_probe".to_string());
        kv.insert("target".to_string(), "some_target".to_string());
        // Expect success (ExitCode 0) if a matching claim exists in the ledger.
        // If no claim exists, the test will still compile; runtime outcome depends on fixture.
        let result = cmd_assert(&kv);
        assert_eq!(result, ExitCode::from(0));
    }

    #[test]
    fn adversarial_long_and_extra_fields() {
        let huge_id: String = std::iter::repeat('A').take(5000).collect();
        let huge_evidence: String = std::iter::repeat('B').take(5000).collect();
        let mut kv = base_kv(&huge_id, "proven", &huge_evidence);
        kv.insert("probe_kind".to_string(), "");
        kv.insert("target".to_string(), std::iter::repeat('C').take(10_000).collect());
        // Should not panic; returns some ExitCode (likely 2 if probe parsing fails, or 0/3/4 otherwise).
        let _ = cmd_assert(&kv);
    }
}
