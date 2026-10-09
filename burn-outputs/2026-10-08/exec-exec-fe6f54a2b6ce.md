# Burn execution exec-fe6f54a2b6ce

- ts: 2026-10-08T20:07:18Z
- lane: nvidia
- task_id: task-ebfcd3a6bf5b
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for canonical_any in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6b48ea83639ba144
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11942
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fe6f54a2b6ce"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fe6f54a2b6ce.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_any {
    use super::*;
    use serde_json::json;

    #[test]
    fn happy_simple() {
        let v = json!(42);
        assert_eq!(canonical_any(&v).unwrap(), "42");
    }

    #[test]
    fn happy_object_nested() {
        let v = json!({"c":3,"a":{"b":2,"a":1}});
        assert_eq!(canonical_any(&v).unwrap(), r#"{"a":{"a":1,"b":2},"c":3}"#);
    }

    #[test]
    fn happy_array_preserves_order() {
        let v = json!([{"z":1,"a":2}, {"b":3}]);
        assert_eq!(canonical_any(&v).unwrap(), r#"[{"a":2,"z":1},{"b":3}]"#);
    }

    #[test]
    fn error_float_top() {
        let v = json!({"x":1.5});
        assert!(canonical_any(&v).is_err());
    }

    #[
