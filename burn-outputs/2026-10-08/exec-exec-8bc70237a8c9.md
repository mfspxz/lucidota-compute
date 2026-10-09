# Burn execution exec-8bc70237a8c9

- ts: 2026-10-08T20:40:35Z
- lane: nvidia
- task_id: task-426f53deda9d
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for fmt in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d339d5ca80136a08
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15366
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8bc70237a8c9"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8bc70237a8c9.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use super::StoreError;

    #[test]
    fn fmt_io() {
        let err = StoreError::Io("test error".to_string());
        let s = format!("{}", err);
        assert_eq!(s, "io: test error");
    }

    #[test]
    fn fmt_corrupt() {
        let err = StoreError::Corrupt {
            file: "data.json".to_string(),
            line: 42,
            msg: "bad json".to_string(),
        };
        let s = format!("{}", err);
        assert_eq!(s, "AUDIT FAIL data.json line 42: bad json");
    }

    #[test]
    fn fmt_chain() {
        let err = StoreError::Chain {
            file: "ledger".to_string(),
            line: 0,
            msg: "link broken".to_string(),
        };
        let s = format!("{}", err);
        assert_eq!(s, "AUDIT FAIL ledger chain line 0: link broken");
    }

    #[test]
    fn fmt_semantic() {
        let err = StoreError::Semantic("unknown kind".to_string());
        let s = format!("{}", err);
        assert_eq!(s, "semantic: unknown kind");
    }

    #[test]
    fn fmt_error_path_empty() {
        let err = StoreError::Io("".to_string());
        assert_eq!(format!("{}", err), "io: ");
        let err = StoreError::Corrupt {
            file: "".to_string(),
            line: 1,
            msg: "".to_string(),
        };
        assert_eq!(format!("{}", err), "AUDIT FAIL  line 1: ");
        let err = StoreError::Chain {
            file: "".to_string(),
            line: 1,
            msg: "".to_string(),
        };
        assert_eq!(format!("{}", err), "AUDIT FAIL  chain line 1: ");
        let err = StoreError::Semantic("".to_string());
        assert_eq!(format!("{}", err), "semantic: ");
    }

    #[test]
    fn fmt_adversarial() {
        let huge_line = usize::MAX;
        let long_str = "x".repeat(10_000);
        let err = StoreError::Corrupt {
            file: long_str.clone(),
            line: huge_line,
            msg: long_str,
        };
        let s = format!("{}", err);
        assert!(!s.is_empty());
        assert!(s.starts_with("AUDIT FAIL"));
        assert!(s.contains(&format!("line {}", huge_line)));
    }
}
