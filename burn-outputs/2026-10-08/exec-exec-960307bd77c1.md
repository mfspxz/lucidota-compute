# Burn execution exec-960307bd77c1

- ts: 2026-10-08T20:39:40Z
- lane: nvidia
- task_id: task-8062fc4cf5c7
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for str_field in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5b7d77625d096674
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22929
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-960307bd77c1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-960307bd77c1.txt

## Output excerpt

#[cfg(test)]
mod tests_str_field {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn happy_path_simple() {
        let mut m = Map::new();
        m.insert("name".to_string(), json!("Alice"));
        assert_eq!(str_field(&m, "name", 10).unwrap(), "Alice");
    }

    #[test]
    fn happy_path_empty_string() {
        let mut m = Map::new();
        m.insert("empty".to_string(), json!(""));
        assert_eq!(str_field(&m, "empty", 5).unwrap(), "");
    }

    #[test]
    fn happy_path_unicode_and_whitespace() {
        let mut m = Map::new();
        let s = "  \u{2603}☃  ";
        m.insert("weird".to_string(), json!(s));
        assert_eq!(str_field(&m, "weird", 0).unwrap(), s);
    }

    #[test]
    fn error_missing_field() {
        let m = Map::new();
        let err = str_field(&m, "missing", 42).unwrap_err();
        assert_eq!(err, format!("line {}: missing required field {:?}", 42, "missing"));
    }

    #[test]
    fn error_wrong_type() {
        let mut m = Map::new();
        m.insert("number".to_string(), json!(42));
        let err = str_field(&m, "number", 7).unwrap_err();
        assert_eq!(err, format!("line {}: missing required field {:?}", 7, "number"));
    }

    #[test]
    fn adversarial_hostile_input() {
        let mut m = Map::new();
        let big = std::iter::repeat('🦀').take(10_000).collect::<String>();
        m.insert("".to_string(), json!(big));
        let res = str_field(&m, "", usize::MAX);
        assert!(res.is_ok());
        assert_eq!(res.unwrap(), big);
    }
}
