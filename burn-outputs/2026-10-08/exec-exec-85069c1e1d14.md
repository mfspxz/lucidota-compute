# Burn execution exec-85069c1e1d14

- ts: 2026-10-08T20:51:41Z
- lane: nvidia
- task_id: task-8c00ee01404d
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for verify_bundle in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 544483b0f7ca3906
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28796
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-85069c1e1d14"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-85069c1e1d14.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_verify_bundle {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn happy_path_single_record() {
        let bundle = json!({
            "bundle": crate::BUNDLE_VERSION,
            "claim_id": "single",
            "records": vec![
                json!({
                    "schema": 1,
                    "prev": json!(null),
                    "data": json!({})
                })
            ],
            "bundle_hash": "placeholder_hash",
            "claim_status": json
