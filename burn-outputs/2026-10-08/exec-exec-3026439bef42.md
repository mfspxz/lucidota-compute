# Burn execution exec-3026439bef42

- ts: 2026-10-08T21:16:24Z
- lane: nvidia
- task_id: task-a2d611e074d2
- kind: testgen_rs (round 17)
- objective: generate 6 unit tests for fmt in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 24d2ed0752ee68c4
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12284
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3026439bef42"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3026439bef42.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use super::StoreError;
    use std::fmt::Write;

    #[test]
    fn test_fmt_io() {
        let err = StoreError::Io("test error".to_string());
        let s = format!("{}", err);
        assert_eq!(s, "io: test error");
    }

    #[test]
    fn test_fmt_semantic() {
        let err = StoreError::Semantic("semantic issue".to_string());
        let s = format!("{}", err);
        assert_eq!(s, "semantic: semantic issue");
    }

    #[test]
    fn test_fmt_corrupt() {
        let err = StoreError::Corrupt {
            file: "data.json".to_string(),
            line: 42,
            msg: "missing bracket".to_string(),
        };
        let s = format!("{}", err);
        assert_eq!(s, "AUDIT FAIL data.json line 42: missing bracket");
    }

    #[test]
    fn test_fmt_chain() {
        let err = StoreError::Chain {
            file: "log.txt".to_string(),
            line: 7,
            msg: "link broken".to_string(),
        };
        let s = format!("{}", err);
        assert_eq!(s, "AUDIT FAIL log.txt chain line 7: link broken");
    }

    #[test]
    fn test_fmt_special_chars_in_message() {
        let err = StoreError::Io("message with {braces} and %".to_string());
        let s = format!("{}", err);
        assert_eq!(s, "io: message with {braces} and %");
    }

    #[test]
    fn test_fmt_adversarial_newlines_and_nulls() {
        let file = "file\nwith\nnewline\x00null".to_string();
        let err = StoreError::Corrupt {
            file,
            line: 1,
            msg: "msg".to_string(),
        };
        let s = format!("{}", err);
        assert!(s.starts_with("AUDIT FAIL "));
        assert!(s.ends_with(": msg"));
    }
}
