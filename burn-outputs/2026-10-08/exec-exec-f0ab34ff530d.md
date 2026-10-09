# Burn execution exec-f0ab34ff530d

- ts: 2026-10-08T21:09:23Z
- lane: nvidia
- task_id: task-0243854f4dbe
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for hash_record in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9e6ce2fdd15ffca8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15715
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f0ab34ff530d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f0ab34ff530d.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::json;

    #[test]
    fn happy_path_simple_object() {
        let v = json!({ "foo": 42, "bar": true });
        let h1 = hash_record(&v).expect("hash succeeded");
        let h2 = hash_record(&v).expect("hash succeeded");
        assert_eq!(h1, h2);
    }

    #[test]
    fn happy_path_empty_object() {
        let v = json!({});
        let h = hash_record(&v).expect("hash succeeded");
        // hash of empty object should be deterministic
        assert_eq!(
            h,
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        );
    }

    #[test]
    fn happy_path_nested_array_and_object() {
        let v = json!({
            "list": [1, "two", false, null],
            "obj": { "x": [ { "y": 0 } ] }
        });
        let h1 = hash_record(&v).expect("hash succeeded");
        let h2 = hash_record(&v).expect("hash succeeded");
        assert_eq!(h1, h2);
    }

    #[test]
    fn error_path_float_in_object() {
        let v = json!({ "bad": 3.14 });
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn error_path_float_in_array() {
        let v = json!({ "nums": [1, 2.0, 3] });
        assert!(hash_record(&v).is_err());
    }

    #[test]
    #[should_panic = false] // ensure we do not panic on hostile input
    fn adversarial_deep_nesting() {
        // Build a deeply nested object: {"a":{"a":{...}}} depth 1000
        let mut v = json!({});
        for _ in 0..1000 {
            v = json!({ "a": v });
        }
        // The call should either return Ok(_) or Err(_), but must not panic.
        let _ = hash_record(&v);
    }
}
