# Burn execution exec-dcd4a31a0b23

- ts: 2026-10-08T20:57:43Z
- lane: nvidia
- task_id: task-aeafa23d6c97
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for strf in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 716ee1efc9834410
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 89376
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-dcd4a31a0b23"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-dcd4a31a0b23.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::strf;
    use serde_json::{json, Value};
    use std::collections::BTreeMap;

    #[test]
    fn test_strf_present_string() {
        let mut m = BTreeMap::new();
        m.insert("k".to_string(), json!("v"));
        assert_eq!(strf(&m, "k"), "v");
        // deterministic check: output length equals expected length
    }

    #[test]
    fn test_strf_present_nonstring() {
        let mut m = BTreeMap::new();
        m.insert("k".to_string(), json!(123));
        assert_eq!(strf(&m, "k"), "");
        // deterministic check: non‑string yields empty string
    }

    #[test]
    fn test_strf_missing_key() {
        let mut m = BTreeMap::new();
        m.insert("other".to_string(), json!("x"));
        assert_eq!(strf(&m, "missing"), "");
        // deterministic check: absent key yields empty string
    }

    #[test]
    fn test_strf_empty_string_value() {
        let mut m = BTreeMap::new();
        m.insert("k".to_string(), json!(""));
        assert_eq!(strf(&m, "k"), "");
        // deterministic check: empty string value yields empty string
    }

    #[test]
    fn test_strf_null_value() {
        let mut m = BTreeMap::new();
        m.insert("k".to_string(), json!(null));
        assert_eq!(strf(&m, "k"), "");
        // deterministic check: JSON null treated as missing
    }

    #[test]
    fn test_strf_adversarial_long_key() {
        let long_key = "a".repeat(10_000);
        let mut m = BTreeMap::new();
        m.insert(long_key.clone(), json!("deep"));
        assert_eq!(strf(&m, &long_key), "deep");
        // deterministic check: function does not panic on excessively long key
    }
}
