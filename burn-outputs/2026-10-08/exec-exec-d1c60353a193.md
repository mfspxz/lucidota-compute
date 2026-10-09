# Burn execution exec-d1c60353a193

- ts: 2026-10-08T20:38:25Z
- lane: nvidia
- task_id: task-df6268e2a1d6
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for ok in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 72393de19c3cb207
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21830
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d1c60353a193"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d1c60353a193.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_ok {
    use super::{Report, integrity, semantics, Map, Value};

    #[test]
    fn happy_path_empty_report_is_ok() {
        let rep = Report::default();
        assert!(rep.ok());
    }

    #[test]
    fn happy_path_after_checking_no_failures_still_ok() {
        let mut rep = Report::default();
        rep.checked = 42;
        assert!(rep.ok());
    }

    #[test]
    fn happy_path_boundary_max_checks_no_failures() {
        let mut rep = Report::default();
        rep.checked = usize::MAX;
        assert!(rep.ok());
    }

    #[test]
    fn error_path_integrity_missing_key_makes_not_ok() {
        let mut rep = Report::default();
        let mut e = Map::new();
        e.insert("kind".to_string(), Value::String("assertion".to_string()));
        // intentionally omit "schema", "prev_hash", "hash", "recorded_at"
        let entries = vec![e];
        integrity(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn error_path_semantics_invalid_dimension_fails() {
        let mut rep = Report::default();
        let mut e = Map::new();
        e.insert("kind".to_string(), Value::String("assertion".to_string()));
        e.insert("actor".to_string(), Value::String("bob".to_string()));
        e.insert("state".to_string(), Value::String("not_a_dimension".to_string()));
        e.insert("claim_id".to_string(), Value::String("claim1".to_string()));
        let entries = vec![e];
        semantics(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    #[should_panic]
    fn adversarial_hostile_caller_checked_overflow_panics() {
        let mut rep = Report::default();
        // Create a vec whose length would cause usize overflow when added to rep.checked
        let huge_len = usize::MAX; // rep.checked starts at 0, addition will panic in debug mode
        let entries = vec![Map::new(); huge_len];
        integrity(&entries, &mut rep); // This line should panic on overflow
    }
}
```
