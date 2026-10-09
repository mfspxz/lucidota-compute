# Burn execution exec-5beac9ada744

- ts: 2026-10-08T20:15:00Z
- lane: nvidia
- task_id: task-e2d67f25d384
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for canonical_any in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 33fceed4c72bae10
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23705
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5beac9ada744"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5beac9ada744.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_any {
    use super::*;
    use serde_json::json;

    #[test]
    fn test_canonical_any_empty_object() {
        let v = json!({});
        assert_eq!(canonical_any(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn test_canonical_any_mixed_types() {
        let v = json!({
            "bool": true,
            "null": null,
            "num": 42,
            "str": "hello",
            "arr": [1, "two", false],
            "obj": {"x": 10, "y": 20}
        });
        let expected = r#"{"arr":[1,"two",false],"bool":true,"null":null,"num":42,"obj":{"x":10,"y":20},"str":"hello"}"#;
        assert_eq!(canonical_any(&v).unwrap(), expected);
    }

    #[test]
    fn test_canonical_any_unicode_and_escaping() {
        let v = json!({
            "café": "café",
            "emoji": "😀",
            "quote": "He said \"Hello\"",
            "backslash": "C:\\temp",
            "control": "line1\nline2\ttab"
        });
        let expected = r#"{"backslash":"C:\\\\temp","café":"café","control":"line1\nline2\ttab","emoji":"😀","quote":"He said \"Hello\"}"#;
        assert_eq!(canonical_any(&v).unwrap(), expected);
    }

    #[test]
    fn test_canonical_any_rejects_float() {
        let v = json!({"x": 1.5});
        assert!(canonical_any(&v).is_err());
    }

    #[test]
    fn test_canonical_any_rejects_float_integral() {
        let v = json!({"x": 2.0});
        assert!(canonical_
