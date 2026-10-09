# Burn execution exec-7310bafb9985

- ts: 2026-10-08T20:27:11Z
- lane: nvidia
- task_id: task-d967f00ef18d
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for canonical_value in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ec8f6e05d8ec7eb9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22052
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7310bafb9985"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7310bafb9985.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn nested_sorting() {
        let v = json!({"c": {"z": 1, "a": 2}, "b": [3, {"x": 5, "a": 4}]});
        let expected = json!({"b":
