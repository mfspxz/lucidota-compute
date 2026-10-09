# Burn execution exec-d868650d7b9a

- ts: 2026-10-08T20:15:39Z
- lane: nvidia
- task_id: task-16f6a7351569
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for cmd_verify in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 36b10639b4304554
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21520
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d868650d7b9a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d868650d7b9a.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_cmd_verify {
    use super::*;
    use crate::{model, ledger, probe};
    use std::collections::BTreeMap;
    use std::process::ExitCode;

    #[test]
    fn verify_happy_path_with_id_and_proven_state() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "claim123".to_string());
        kv.insert("state".to_string(), "proven".to_string());
        // assume a valid probe contract exists in the ledger for this claim/state
        let code = cmd_verify(&kv);
        assert_eq!(code, ExitCode::from(0));
    }

    #[test]
    fn verify_empty_id_returns_error() {
        let mut kv = BTreeMap::new();
        kv.insert("state".to_string(), "proven".to_string());
        let code = cmd_verify(&kv);
        assert_eq!(code, ExitCode::from(2));
    }

    #[test]
    fn verify_unknown_state_returns_error() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "claim1".to_string());
        kv.insert("state".to_string(), "unknown_state".to_string());
        let code = cmd_verify(&kv);
        assert_eq!(code, ExitCode::from(2));
    }

    #[test]
    fn verify_unknown_claim_returns_error() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "nonexistent_claim".to_string());
        kv.insert("state".to_string(), "proven".to_string());
        // ledger loads but contains no claim with this id
        let code = cmd_verify(&kv);
        assert_eq!(code, ExitCode::from(4));
    }

    #[test]
    fn verify_missing_probe_contract_returns_error() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "claim1".to_string());
        kv.insert("state".to_string(), "proven".to_string());
        // claim exists but no assertion with a probe for this (claim, state)
        let code = cmd_verify(&kv);
        assert_eq!(code, ExitCode::from(4));
    }

    #[test]
    fn verify_adversarial_probe_kind_invalid() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "claim1".to_string());
        kv.insert("state".to_string(), "proven".to_string());
        // malicious input attempting to break probe parsing
        kv.insert("probe_kind".to_string(), "invalid; rm -rf /".to_string());
        let code = cmd_verify(&kv);
        // probe::from_kv should fail, yielding exit code 2
        assert_eq!(code, ExitCode::from(2));
    }
}
```
