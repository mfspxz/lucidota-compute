# Burn execution exec-ec4d9c5c268c

- ts: 2026-10-08T20:49:14Z
- lane: nvidia
- task_id: task-127c62b691f8
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for str_field in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b6f3fec0df9febd4
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16233
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ec4d9c5c268c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ec4d9c5c268c.txt

## Output excerpt

#[cfg(test)]
mod tests_str_field {
    use super::*;

    #[test]
    fn happy_path_basic() {
        let mut m = Map::new();
        m.insert("name".to_string(), Value::String("Alice".to_string()));
        assert_eq!(str_field(&m, "name", 10), Ok("Alice".to_string()));
    }

    #[test]
    fn happy_path_empty_string() {
        let mut m = Map::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        assert_eq!(str_field(&m, "empty", 5), Ok("".to_string()));
    }

    #[test]
    fn happy_path_unicode_and_whitespace() {
        let mut m = Map::new();
        m.insert("msg".to_string(), Value::String("  🚀  \n\t".to_string()));
        assert_eq!(str_field(&m, "msg", 1), Ok("  🚀  \n\t".to_string()));
    }

    #[test]
    fn error_missing_field() {
        let m = Map::new();
        assert_eq!(str_field(&m, "missing", 3), Err("line 3: missing required field \"missing\"".to_string()));
    }

    #[test]
    fn error_wrong_type() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        assert_eq!(str_field(&m, "num", 7), Err("line 7: missing required field \"num\"".to_string()));
    }

    #[test]
    fn adversarial_embedded_null_bytes() {
        let mut m = Map::new();
        let s = "foo\0bar".to_string();
        m.insert("bad".to_string(), Value::String(s));
        assert_eq!(str_field(&m, "bad", 99), Ok("foo\0bar".to_string()));
    }
}
