# Burn execution exec-0c2916b779fb

- ts: 2026-10-08T20:32:53Z
- lane: nvidia
- task_id: task-5c3807b84284
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for cmd_assert in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 19981825ecb2d90b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14791
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0c2916b779fb"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0c2916b779fb.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_assert {
    use std::collections::BTreeMap;
    use crate::{cmd_assert, model, ledger, probe};
    use std::process::ExitCode;

    fn base_kv() -> BTreeMap<String, String> {
        let mut m = BTreeMap::new();
        m.insert("id".into(), "test_id".into());
        m.insert("state".into(), model::DIMS[0].to_string());
        m.insert("evidence".into(), "some evidence".into());
        m
    }

    #[test]
    fn happy_minimal() {
        let mut kv = base_kv();
        assert_eq!(cmd_assert(&kv), ExitCode::from(0));
    }

    #[test]
    fn happy_with_probe() {
        let mut kv = base_kv();
        kv.insert("probe_kind".into(), "dummy".into());
        // Assume probe::from_kv succeeds for "dummy"
        assert_eq!(cmd_assert(&kv), ExitCode::from(0));
    }

    #[test]
    fn happy_with_target() {
        let mut kv = base_kv();
        kv.insert("target".into(), "target_val".into());
        assert_eq!(cmd_assert(&kv), ExitCode::from(0));
    }

    #[test]
    fn error_missing_field() {
        let mut kv = base_kv();
        kv.remove("id");
        assert_eq!(cmd_assert(&kv), ExitCode::from(2));
    }

    #[test]
    fn error_invalid_state() {
        let mut kv = base_kv();
        kv.insert("state".into(), "not_a_state".into());
        assert_eq!(cmd_assert(&kv), ExitCode::from(2));
    }

    #[test]
    fn adversarial_malformed_probe() {
        let mut kv = base_kv();
        kv.insert("probe_kind".into(), ""); // empty kind likely triggers probe::from_kv Err
        assert_eq!(cmd_assert(&kv), ExitCode::from(2));
    }
}
