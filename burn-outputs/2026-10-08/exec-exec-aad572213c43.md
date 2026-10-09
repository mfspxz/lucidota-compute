# Burn execution exec-aad572213c43

- ts: 2026-10-08T20:56:55Z
- lane: nvidia
- task_id: task-5b9ae254fab8
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for fmt in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b9ed936ad8167240
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22435
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-aad572213c43"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-aad572213c43.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_fmt {
    use super::StoreError;
    use std::fmt::Write;

    #[test]
    fn test_fmt_io() {
        let err = StoreError::Io("test io".to_string());
        let mut s = String::new();
        write!(&mut s, "{}", err).unwrap();
        assert_eq!(s, "io: test io");
    }

    #[test]
    fn test_fmt_semantic() {
        let err = StoreError::Semantic("semantic issue".into());
        let mut s = String::new();
        write!(&mut s, "{}", err).unwrap();
        assert_eq!(s, "semantic: semantic issue");
    }

    #[test]
    fn test_fmt_boundary_empty_messages() {
        // Io with empty message
        let err = StoreError::Io("".to_string());
        let mut s = String::new();
        write!(&mut s, "{}", err).unwrap();
        assert_eq!(s, "io: ");
        // Corrupt with empty file and empty message
        let err2 = StoreError::Corrupt {
            file: std::path::PathBuf::from(""),
            line: 1,
            msg: "".into(),
        };
        let mut s2 = String::new();
        write!(&mut s2, "{}", err2).unwrap();
        assert_eq!(s2, "AUDIT FAIL  line 1: ");
    }

    #[test]
    fn test_fmt_corrupt() {
        let err = StoreError::Corrupt {
            file: "foo.json".into(),
            line: 42,
            msg: "bad".into(),
        };
        let mut
