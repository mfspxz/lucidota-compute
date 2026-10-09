# Burn execution exec-4067a92fd36d

- ts: 2026-10-08T20:58:59Z
- lane: nvidia
- task_id: task-686d1441feb7
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for str_field in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4c1ea89f77879e1d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13575
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4067a92fd36d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4067a92fd36d.txt

## Output excerpt

#[cfg(test)]
mod tests_str_field {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn happy_path_basic() {
        let mut m = Map::new();
        m.insert("name".to_string(), Value::String("Alice".to_string()));
        assert_eq!(str_field(&m, "name", 42).unwrap(), "Alice");
    }

    #[test]
    fn happy_path_empty_string() {
        let mut m = Map::new();
        m.insert("nick".to_string(), Value::String("".to_string()));
        assert_eq!(str_field(&m, "nick", 7).unwrap(), "");
    }

    #[test]
    fn happy_path_long_string() {
        let long = "x".repeat(10_000);
        let mut m = Map::new();
        m.insert("data".to_string(), Value::String(long.clone()));
        assert_eq!(str_field(&m, "data", 0).unwrap(), long);
    }

    #[test]
    fn error_missing_field() {
        let m = Map::new();
        let err = str_field(&m, "missing", 13).unwrap_err();
        assert_eq!(err, "line 13: missing required field \"missing\"");
    }

    #[test]
    fn error_wrong_type() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(3.14.into()));
        let err = str_field(&m, "num", 9).unwrap_err();
        assert_eq!(err, "line 9: missing required field \"num\"");
    }

    #[test]
    fn adversarial_null_and_unicode_key() {
        let mut m = Map::new();
        // Unicode key with surrogate-like characters (still valid UTF-8)
        let key = "🧪🔬⚡️".to_string();
        m.insert(key.clone(), Value::Null);
        let err = str_field(&m, &key, 999).unwrap_err();
        assert_eq!(err, format!("line 999: missing required field {:?}", key));
    }
}
