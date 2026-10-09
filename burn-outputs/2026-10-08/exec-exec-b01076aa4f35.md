# Burn execution exec-b01076aa4f35

- ts: 2026-10-08T20:58:17Z
- lane: nvidia
- task_id: task-84178bec26d7
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for canonical_any in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 56095d2221deb9a3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25453
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b01076aa4f35"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b01076aa4f35.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_any {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical_any(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn array_preserves_order() {
        let v = json!([2, 1, {"b": 2, "a": 1}]);
        let expected = r#"[2,1,{"a":1,"b":2}]"#;
        assert_eq!(canonical_any(&v).unwrap(), expected);
    }

    #[test]
    fn nested_object_sorting() {
        let v = json!({"z": 1, "a": {"y": 2, "b": 3}, "c": null});
        let expected = r#"{"a":{"b":3,"y":2},"c":null,"z":1}"#;
        assert_eq!(canonical_any(&v).unwrap(), expected);
    }

    #[test]
    fn float_with_decimal_rejected() {
        assert!(canonical
