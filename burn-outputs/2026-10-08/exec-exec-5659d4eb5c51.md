# Burn execution exec-5659d4eb5c51

- ts: 2026-10-08T20:46:51Z
- lane: nvidia
- task_id: task-cc7722df693a
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for hash_record in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5bcc2654844992f9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 37057
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5659d4eb5c51"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5659d4eb5c51.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::json;

    #[test]
    fn hash_simple_object() {
        // CI check: hash_record must succeed and be deterministic for valid JSON
        let v = json!({"b": 2, "a": 1});
        let h1 = hash_record(&v).expect("hash should succeed");
        let h2 = hash_record(&v).expect("hash should succeed");
        assert_eq!(h1, h2);
    }

    #[test]
    fn hash_nested_object() {
        // CI check: hash_record must handle nested objects without panicking
        let v = json!({"z":1,"a":{"y":2,"b":3}});
        let h = hash_record(&v).expect("hash should succeed");
        assert_eq!(h, hash_record(&v).expect("hash should succeed"));
    }

    #[test]
    fn hash_array_of_primitives() {
        // CI check: hash_record must work on arrays containing JSON primitives
        let v = json!([1, "two", true, null]);
        let h = hash_record(&v).expect("hash should succeed");
        assert_eq!(h, hash_record(&v).expect("hash should succeed"));
    }

    #[test]
    fn hash_rejects_floats() {
        // CI check: hash_record must propagate canonical's error on floats
        let v = json!({"x": 1.5});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_rejects_nested_floats() {
        // CI check: hash_record must fail when any nested value is a float
        let v = json!({"inner": {"pi": 3.14}});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_resists_large_string() {
        // CI check: hash_record must not panic or exhaust resources on hostile large input
        let big = "x".repeat(1_000_000);
        let v = json!({"data": big});
        let h = hash_record(&v).expect("hash should succeed");
        assert_eq!(h, hash_record(&v).expect("hash should succeed"));
    }
}
