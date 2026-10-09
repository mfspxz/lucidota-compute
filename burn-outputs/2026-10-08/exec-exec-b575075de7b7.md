# Burn execution exec-b575075de7b7

- ts: 2026-10-08T20:08:36Z
- lane: nvidia
- task_id: task-1988943f28ae
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for canonical_value in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9bd03c0d34b4d3ae
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 10311
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b575075de7b7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b575075de7b7.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object_is_canonical() {
        let v = json!({});
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn nested_object_keys_are_sorted() {
        let v = json!({"c": 3, "a": {"b": 2, "a": 1}});
        let expected = json!({"a": {"a": 1, "b":
