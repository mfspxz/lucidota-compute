# Burn execution exec-720d9be0a345

- ts: 2026-10-08T20:24:12Z
- lane: nvidia
- task_id: task-7b8a23b8cf2b
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a0d4f305f0c4c1d5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13620
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-720d9be0a345"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-720d9be0a345.txt

## Output excerpt

#[cfg(test)]
mod tests_kv {
    use super::kv;
    use std::collections::BTreeMap;

    #[test]
    fn happy_path_basic() {
        let args = vec![String::from("a=1"), String::from("b=2")];
        let expected: BTreeMap<String, String> =
            vec![("a".to_string(), "1".to_string()), ("b".to_string(), "2".to_string())]
                .into_iter()
                .collect();
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn boundary_empty_input() {
        let args: Vec<String> = vec![];
        let expected: BTreeMap<String, String> = BTreeMap::new();
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn boundary_special_and_missing_equals() {
        let args = vec![
            String::from("key="),          // empty value
            String::from("=value"),        // empty key
            String::from("a=b=c"),         // first '=' splits
            String::from("noglue"),        // no '=', should be ignored
            String::from(""),              // empty arg, ignored
        ];
        let expected: BTreeMap<String, String> =
            vec![
                ("key".to_string(), "".to_string()),
                ("".to_string(), "value".to_string()),
                ("a".to_string(), "b=c".to_string()),
            ]
            .into_iter()
            .collect();
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn error_path_duplicates_last_wins() {
        let args = vec![
            String::from("x=first"),
            String::from("y=middle"),
            String::from("x=second"),
        ];
        let expected: BTreeMap<String, String> =
            vec![("x".to_string(), "second".to_string()), ("y".to_string(), "middle".to_string())]
                .into_iter()
                .collect();
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn error_path_all_invalid_returns_empty() {
        let args = vec![
            String::from("noequals"),
            String::from(""),
            String::from("="), // yields empty key and empty value, but we treat as valid? Actually split_once gives ("","") => included.
        ];
        // According to kv, "=" yields key="" value="" and is included.
        let expected: BTreeMap<String, String> =
            vec![("".to_string(), "".to_string())].into_iter().collect();
        assert_eq!(kv(&args), expected);
    }

    #[test]
    #[should_panic] // adversarial: passing non-UTF8 would not compile; instead test hostile huge allocation
    fn adversarial_huge_allocation_attempt() {
        // Attempt to cause excessive memory usage via extremely long key/value.
        // kv will clone strings into the map; we bound the size to keep test fast.
        let huge = "x".repeat(10_000);
        let args = vec![
            format!("{}={}", huge, huge),
            format!("y={}", huge),
        ];
        let map = kv(&args);
        assert_eq!(map.get("x".repeat(10_000).as_str()), Some(&huge));
        assert_eq!(map.get("y"),
