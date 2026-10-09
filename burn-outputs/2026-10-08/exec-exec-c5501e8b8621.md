# Burn execution exec-c5501e8b8621

- ts: 2026-10-08T20:29:56Z
- lane: nvidia
- task_id: task-5c6e2818fb03
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for ledger_path in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a7f3db8eb594caf2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 49821
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c5501e8b8621"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c5501e8b8621.txt

## Output excerpt

#[cfg(test)]
mod tests_ledger_path {
    use super::{ledger_path, read_strict, LedgerError};
    use std::env;
    use std::fs;
    use std::io::Write;

    #[test]
    fn test_ledger_path_default() {
        env::remove_var("PL_LEDGER");
        assert_eq!(ledger_path(), "/home/hatch/workspace/proof-ledger/ledger.jsonl");
    }

    #[test]
    fn test_ledger_path_set() {
        env::set_var("PL_LEDGER", "/custom/path/ledger.jsonl");
        assert_eq!(ledger_path(), "/custom/path/ledger.jsonl");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_ledger_path_empty_string() {
        env::set_var("PL_LEDGER", "");
        assert_eq!(ledger_path(), "");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_read_strict_missing_file_returns_empty() {
        let tmp = env::temp_dir().join("nonexistent_ledger.jsonl");
        env::set_var("PL_LEDGER", tmp.to_string_lossy().as_ref());
        let res = read_strict();
        assert!(res.is_ok());
        let vec = res.unwrap();
        assert!(vec.is_empty());
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_read_strict_truncated_file_error() {
        let tmp = env::temp_dir().join("truncated_ledger.jsonl");
        let mut f = fs::File::create(&tmp).expect("create file");
        f.write_all(r#"{"hash":"abc","schema":1}"#.as_bytes()).expect("write");
        env::set_var("PL_LEDGER", tmp.to_string_lossy().as_ref());
        match read_strict() {
            Err(LedgerError::Corrupt { line, msg }) => {
                assert_eq!(line, 1);
                assert!(msg.contains("truncated"));
            }
            other => panic!("expected Corrupt error, got {:?}", other),
        }
        env::remove_var("PL_LEDGER");
        let _ = fs::remove_file(tmp);
    }

    #[test]
    fn test_adversarial_ledger_path_is_directory() {
        let tmpdir = env::temp_dir().join("ledger_dir");
        fs::create_dir_all(&tmpdir).expect("create dir");
        env::set_var("PL_LEDGER", tmpdir.to_string_lossy().as_ref());
        match read_strict() {
            Err(LedgerError::Io(_)) => {}
            other => panic!("expected Io error, got {:?}", other),
        }
        env::remove_var("PL_LEDGER");
        let _ = fs::remove_dir_all(tmpdir);
    }
}
