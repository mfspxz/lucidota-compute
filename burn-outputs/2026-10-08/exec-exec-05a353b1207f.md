# Burn execution exec-05a353b1207f

- ts: 2026-10-08T20:53:22Z
- lane: nvidia
- task_id: task-5c64a102135d
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: dc1ab87387a93c5e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18670
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-05a353b1207f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-05a353b1207f.txt

## Output excerpt

#[cfg(test)]
mod tests_kv {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn happy_path_basic() {
        let args = vec![
            "id=foo".to_string(),
            "statement=bar".to_string(),
            "scope=baz".to_string(),
        ];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("id".to_string(), "foo".to_string());
        expected.insert("statement".to_string(), "bar".to_string());
        expected.insert("scope".to_string(), "baz".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn happy_path_duplicates_prefer_last() {
        let args = vec![
            "id=first".to_string(),
            "id=second".to_string(),
            "id=third".to_string(),
        ];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("id".to_string(), "third".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn boundary_empty_and_non_kv() {
        let args = vec![
            "noequals".to_string(),
            "".to_string(),
            "=".to_string(),
            "key=".to_string(),
            "=value".to_string(),
        ];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("key".to_string(), "".to_string());
        expected.insert("".to_string(), "value".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn error_path_multiple_equals_split_once() {
        let args = vec![
            "a=b=c=d".to_string(),
        ];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("a".to_string(), "b=c=d".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn error_path_ignores_non_string_like() {
        let args = vec![
            "😀=👍".to_string(),
            "🚀".to_string(),
        ];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("😀".to_string(), "👍".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn adversarial_hostile_caller_overflow() {
        let huge_key = "k".repeat(10_000);
        let huge_val = "v".repeat(10_000);
        let args = vec![format!("{}={}", huge_key, huge_val)];
        let map = kv(&args);
        assert_eq!(map.get(huge_key.as_str()), Some(&huge_val));
    }
}
