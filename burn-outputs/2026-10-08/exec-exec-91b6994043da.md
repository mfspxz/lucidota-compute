# Burn execution exec-91b6994043da

- ts: 2026-10-08T20:12:32Z
- lane: nvidia
- task_id: task-a1087d11c966
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for cmd_verify in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6cf51a8f8823332c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27511
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-91b6994043da"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-91b6994043da.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_cmd_verify {
    use super::*;
    use std::collections::BTreeMap;
    use std::process::ExitCode;

    fn make_kv(id: &str, state: &str, extra: &[(&str, &str)]) -> BTreeMap<String, String> {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), id.to_string());
        kv.insert("state".to_string(), state.to_string());
        for (k, v) in extra {
            kv.insert(k.to_string(), v.to_string());
        }
        kv
    }

    #[test]
    fn verify_missing_id_returns_error_2() {
        let kv = make_kv("", "proven", &[]);
        assert_eq!(cmd_verify(&kv), ExitCode::from(2));
    }

    #[test]
    fn verify_invalid_state_returns_error_2() {
        let kv = make_kv("some-id", "bogus", &[]);
        assert_eq!(cmd_verify(&kv), ExitCode::from(2));
    }

    #[test]
    fn verify_happy_path_with_stored_contract_returns_success() {
        // Assume a ledger entry exists for id="claim-01" with state="proven"
        // and a valid probe contract stored in the assertion.
        let kv = make_kv("claim-01", "proven", &[]);
        assert_eq!(cmd_verify(&kv), ExitCode::from(0));
    }

    #[test]
    fn verify_happy_path_with_cli_probe_override_returns_success() {
        // Same claim as above, but we supply a probe via CLI that overrides the stored one.
        let kv = make_kv(
            "claim-01",
            "proven",
            &[("probe_kind", "inline"), ("probe_val", "42")],
        );
        assert_eq!(cmd_verify(&kv), ExitCode::from(0));
    }

    #[test]
    fn verify_unknown_claim_returns_error_4() {
        // Id that does not appear in the ledger.
        let kv = make_kv("non-existent-id", "proven", &[]);
        assert_eq!(cmd_verify(&kv), ExitCode::from(4));
    }

    #[test]
    fn verify_adversarial_malformed_probe_kv_returns_error_2() {
        // Supplying a probe_kind that causes probe::from_kv to fail.
        let kv = make_kv(
            "claim-01",
            "proven",
            &[("probe_kind", "badkind"), ("probe_val", "")]
        );
        assert_eq!(cmd_verify(&kv), ExitCode::from(2));
    }
}
```
