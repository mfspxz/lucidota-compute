# Burn execution exec-884e42d90c2f

- ts: 2026-10-08T20:56:43Z
- lane: nvidia
- task_id: task-f082cdedff2a
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f5b47b02e4d87c0a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23772
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-884e42d90c2f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-884e42d90c2f.txt

## Output excerpt

#[cfg(test)]
mod tests_kv {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn kv_basic() {
        // Happy-path: correct parsing of key=value pairs.
        let args = vec!["id=123".to_string(), "statement=hello".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("id".to_string(), "123".to_string());
        expected.insert("statement".to_string(), "hello".to_string());
        assert_eq!(map, expected);
        // Deterministic CI check: map must contain exactly the two expected entries.
        assert_eq!(map.len(), 2);
    }

    #[test]
    fn kv_empty() {
        // Boundary: no arguments yields empty map.
        let args: Vec<String> = vec![];
        assert_eq!(kv(&args), BTreeMap::new());
        // Deterministic CI check: length must be zero.
        assert!(kv(&args).is_empty());
    }

    #[test]
    fn kv_ignores_malformed() {
        // Boundary: malformed entries (no '=', empty key/value) are ignored or produce empty strings.
        let args = vec![
            "noequals".to_string(),
            "also=".to_string(),
            "=value".to_string(),
            "key=value".to_string(),
        ];
        let map = kv(&args);
        // Deterministic CI checks: only entries with a '=' produce map entries.
        assert_eq!(map.len(), 3);
        assert_eq!(map.get("also"), Some(&"".to_string()));
        assert_eq!(map.get(""), Some(&"value".to_string()));
        assert_eq!(map.get("key"), Some(&"value".to_string()));
    }

    #[test]
    fn kv_handles_unicode() {
        // Error-path: ensure Unicode is handled without panics.
        let args = vec!["😀=👍".to_string(), "naïve=café".to_string()];
        let map = kv(&args);
        assert_eq!(map.get("😀"), Some(&"👍".to_string()));
        assert_eq!(map.get("naïve"), Some(&"café".to_string()));
        // Deterministic CI check: map length equals number of provided pairs.
        assert_eq!(map.len(), 2);
    }

    #[test]
    fn kv_large_values() {
        // Error-path: very large values should not cause panics or excessive memory use in test.
        let big = "x".repeat(10_000);
        let args = vec![format!("key={}", big)];
        let map = kv(&args);
        assert_eq!(map.get("key"), Some(&big));
        // Deterministic CI check: value length matches input length.
        assert_eq!(map.get("key").map(|s| s.len()), Some(big.len()));
    }

    #[test]
    fn kv_adversarial() {
        // Adversarial: hostile input with spaces, multiple '=', null bytes, etc.
        let args = vec![
            " key = value ".to_string(),
            "===".to_string(),
            "=\x00".to_string(),
            "normal=ok".to_string(),
        ];
        let map = kv(&args);
        // Deterministic CI checks:
        // - map contains exactly three distinct keys after overwrites.
        assert_eq!(map.len(), 3);
        // - key with surrounding spaces preserved.
        assert_eq!(map.get(" 
