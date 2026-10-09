# Burn execution exec-edef0fc670c4

- ts: 2026-10-08T20:07:17Z
- lane: nvidia
- task_id: task-4514340a2086
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for canonical in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4519662614e93e70
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12450
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-edef0fc670c4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-edef0fc670c4.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), "{}");
    }

    #[test]
    fn nested_object_and_array() {
        let v = json!({
            "c": [ {"z": 1, "a": 2} ],
            "a": {"x": 9, "m": 3},
            "b": null
        });
        let expected = r#"{"a":{"m":3,"x":9},"b":null,"c":[
