# Burn execution exec-adf75a6571f7

- ts: 2026-10-08T20:59:52Z
- lane: nvidia
- task_id: task-3deb09dddb8d
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 65cd2ac5df503fb8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15459
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-adf75a6571f7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-adf75a6571f7.txt

## Output excerpt

#[cfg(test)]
mod tests_kv {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn kv_empty() {
        assert_eq!(kv(&[]), BTreeMap::new());
    }

    #[test]
    fn kv_single_pair() {
        let args = vec!["id=42".to_string()];
        let mut expected = BTreeMap::new();
        expected.insert("id".to_string(), "42".to_string());
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn kv_multiple_and_boundary() {
        let args = vec![
            "a=1".to_string(),
            "b=2=c".to_string(),
            "=emptykey".to_string(),
            "novalue".to_string(),
            "key=".to_string(),
        ];
        let mut expected = BTreeMap::new();
        expected.insert("a".to_string(), "1".to_string());
        expected.insert("b".to_string(), "2=c".to_string());
        expected.insert("".to_string(), "emptykey".to_string());
        expected.insert("key".to_string(), "".to_string());
        // "novalue" lacks '=', should be ignored
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn kv_ignores_non_kv() {
        let args = vec!["nov".to_string(), "also".to_string()];
        assert_eq!(kv(&args), BTreeMap::new());
    }

    #[test]
    fn kv_handles_empty_strings() {
        let args = vec!["".to_string(), "=".to_string(), "=x".to_string(), "y=".to_string()];
        let mut expected = BTreeMap::new();
        expected.insert("".to_string(), "".to_string()); // from "="
        expected.insert("".to_string(), "x".to_string()); // from "=x" (overwrites previous "")
        expected.insert("y".to_string(), "".to_string()); // from "y="
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn kv_adversarial_unicode_and_length() {
        let long_val = "🚀=🌟".repeat(500); // ensures length > default stack limits
        let args = vec![
            long_val.clone(),
            "🔟=✅".to_string(),
            "no-equals-sign🚫".to_string(),
        ];
        let mut expected = BTreeMap::new();
        // first arg: split on first '=', key is "🚀", value is the rest
        let (k, v) = long_val.split_once('=').expect("must contain '='");
        expected.insert(k.to_string(), v.to_string());
        expected.insert("🔟".to_string(), "✅".to_string());
        // the third arg lacks '=', should be ignored
        assert_eq!(kv(&args), expected);
    }
}
