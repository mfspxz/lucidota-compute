# Burn execution exec-547b545db393

- ts: 2026-10-08T20:32:01Z
- lane: nvidia
- task_id: task-50a108eb8101
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for strf in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: adef670d2989ec8d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24145
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-547b545db393"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-547b545db393.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::strf;
    use serde_json::{Map, Value};

    #[test]
    fn happy_path_found() {
        let mut m = Map::new();
        m.insert("foo".to_string(), Value::String("bar".to_string()));
        assert_eq!(strf(&m, "foo"), Some("bar".to_string()));
    }

    #[test]
    fn happy_path_empty_string() {
        let mut m = Map::new();
        m.insert("foo".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "foo"), Some("".to_string()));
    }

    #[test]
    fn happy_path_missing() {
        let m: Map<String, Value> = Map::new();
        assert_eq!(strf(&m, "foo"), None);
    }

    #[test]
    fn error_path_non_string() {
        let mut m = Map::new();
        m.insert("foo".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "foo"), None);
    }

    #[test]
    fn error_path_null() {
        let mut m = Map::new();
        m.insert("foo".to_string(), Value::Null);
        assert_eq!(strf(&m, "foo"), None);
    }

    #[test]
    fn adversarial_long_key_and_value() {
        let big_key
