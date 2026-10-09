# Burn execution exec-ba8b892585eb

- ts: 2026-10-08T21:03:48Z
- lane: nvidia
- task_id: task-c89fe202128b
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for canonical in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b96badfb7dfca732
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 79107
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ba8b892585eb"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ba8b892585eb.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn sorted_keys_recursive() {
        let v = json!({
            "z": 1,
            "a": {
                "y": 2,
                "b": 3
            },
            "m": [5, {"c": 4, "a": 6}]
        });
        let expected = r#"{"a":{"b":3,"y":2},"m":[5,{"a":6,"c":4}],"z":1}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn unicode_keys_and_values() {
        let v = json!({
            "😀": "✅",
            "α": 42,
            "з": null
        });
        let expected = r#"{"α":42,"з":null,"
