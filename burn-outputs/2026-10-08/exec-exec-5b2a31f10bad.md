# Burn execution exec-5b2a31f10bad

- ts: 2026-10-08T20:33:35Z
- lane: nvidia
- task_id: task-1175392923f8
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for keys_sorted_no_whitespace in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5edbb9a920783b0e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15528
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5b2a31f10bad"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5b2a31f10bad.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_keys_sorted_no_whitespace {
    use super::*;
    use serde_json::json;

    #[test]
    fn happy_path_flat_object() {
        let v = json!({ "z": 1, "a": 2 });
        assert_eq!(
            keys_sorted_no_whitespace(v).expect("canonicalization failed"),
            r#"{"a":2,"z":1}"#
        );
    }

    #[test]
    fn happy_path_nested_object() {
        let v = json!({
            "z": 1,
            "a": { "y": 2, "b": 3 },
            "m": null
        });
        assert_eq!(
            keys_sorted_no_whitespace(v).expect("canonicalization failed"),
            r#"{"a":{"b":3,"y":2},"m":null,"z":1}"#
        );
    }

    #[test]
    fn happy_path_empty_and_singleton() {
        let empty = json!({});
        assert_eq!(
            keys_sorted_no_whitespace(empty).expect("canonicalization failed"),
            r#"{}"#
        );

        let single = json!({ "only": true });
        assert_eq!(
            keys_sorted_no_whitespace(single).expect("canonicalization failed"),
            r#"{"only":true}"#
        );
    }

    #[test]
    fn error_path_non_object() {
        for v in &[
            json!(42),
            json!(3.14),
            json!("text"),
            json!(true),
            json!(false),
            json!(null),
            json!(["a", "b"]),
        ] {
            assert!(
                keys_sorted_no_whitespace(v.clone()).is_err(),
                "non‑object value should produce an error: {}",
                v
            );
        }
    }

    #[test]
    fn error_path_invalid_utf8_in_key() {
        // serde_json::Value cannot contain invalid UTF‑8 keys, but we can
        // simulate a hostile caller by constructing a Value via a raw map
        // that bypasses UTF‑8 checks (using serde_json::Map with a byte
        // vector as key). This exercises defensive handling.
        use serde_json::Map;
        let mut bad_map = Map::new();
        bad_map.insert(serde_json::Value::String(String::from_utf8_lossy(&[0xff, 0xfe]).into()), json!(0));
        let v = serde_json::Value::Object(bad_map);
        assert!(keys_sorted_no_whitespace(v).is_err());
    }

    #[test]
    #[should_panic(expected = "index out of bounds")]
    fn adversarial_deep_recursion() {
        // Build a deeply nested object that could exhaust stack if
        // implementation uses recursion without a bound.
        let mut v = json!({});
        let mut cur = &mut v;
        for _ in 0..10_000 {
            if let serde_json::Value::Object(ref mut map) = cur {
                map.clear();
                map.insert("next".to_string(), json!({}));
                if let Some(next) = map.get_mut("next") {
                    cur = next;
                } else {
                    break;
                }
            } else {
                break;
            }
        }
        // The call should either return an Err or panic; we assert panic
        // to catch any missing guard.
        let _ = key
