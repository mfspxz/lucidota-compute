# Burn execution exec-d0e61b3672e3

- ts: 2026-10-08T20:11:24Z
- lane: nvidia
- task_id: task-39236329dd0d
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for strf in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c925277be945f362
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20302
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d0e61b3672e3"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d0e61b3672e3.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_strf {
    use super::strf;
    use serde_json::{Map, Value};

    fn map_from_pairs<I>(pairs: I) -> Map<String, Value>
    where
        I: IntoIterator,
        I::Item: (Into<String>, Into<Value>),
    {
        let mut m = Map::new();
        for (k, v) in pairs {
            m.insert(k.into(), v.into());
        }
        m
    }

    #[test]
    fn strf_happy_normal() {
        let m = map_from_pairs(vec![("foo".to_string(), "bar".to_string())]);
        assert_eq!(strf(&m, "foo"), Some("bar".to_string()));
    }

    #[test]
    fn strf_happy_empty() {
        let m = map_from_pairs(vec![("empty".to_string(), "".to_string())]);
        assert_eq!(strf(&m, "empty"), Some("".to_string()));
    }

    #[test]
    fn strf_happy_unicode() {
        let m = map_from_pairs(vec![("unicode".to_string(), "🦀🌍".to_string())]);
        assert_eq!(strf(&m, "unicode"), Some("🦀🌍".to_string()));
    }

    #[test]
    fn strf_error_missing() {
        let m = map_from_pairs(vec![("other".to_string(), 42.into())]);
        assert_eq!(strf(&m, "missing"), None);
    }

    #[test]
    fn strf_error_non_string() {
        let m = map_from_pairs(vec![
            ("num".to_string(), 7.into()),
            ("bool".to_string(), true.into()),
            ("null".to_string(), Value::Null),
            ("obj".to_string(), serde_json::json!({ "a": 1 })),
            ("arr".to_string(), serde_json::json!([1, 2, 3])),
        ]);
        assert_eq!(strf(&m, "num"), None);
        assert_eq!(strf(&m, "bool"), None);
        assert_eq!(strf(&m, "null"), None);
        assert_eq!(strf(&m, "obj"), None);
        assert_eq!(strf(&m, "arr"), None);
    }

    #[test]
    fn strf_adversarial_long_string() {
        let big = "x".repeat(10_000);
        let m = map_from_pairs(vec![("big".to_string(), big.clone())]);
        assert_eq!(strf(&m, "big"), Some(big));
    }
}
```
