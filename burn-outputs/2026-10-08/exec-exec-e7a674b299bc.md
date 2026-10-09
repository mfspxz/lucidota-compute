# Burn execution exec-e7a674b299bc

- ts: 2026-10-08T20:14:37Z
- lane: nvidia
- task_id: task-f127f4b0eabf
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for ok in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f7565982d07affd9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21340
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e7a674b299bc"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e7a674b299bc.txt

## Output excerpt

#[cfg(test)]
mod tests_ok {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn ok_when_no_failures() {
        let mut rep = Report::default();
        assert!(rep.ok());
    }

    #[test]
    fn ok_false_when_one_failure() {
        let mut rep = Report::default();
        rep.fail("some failure");
        assert!(!rep.ok());
    }

    #[test]
    fn ok_false_when_many_failures() {
        let mut rep = Report::default();
        for i in 0..50 {
            rep.fail(&format!("failure {}", i));
        }
        assert!(!rep.ok());
    }

    #[test]
    fn integrity_adds_failure_affects_ok() {
        let mut rep = Report::default();
        // Empty map lacks all required keys -> integrity will add a failure
        let entries: Vec<Map<String, Value>> = vec![Map::new()];
        integrity(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn semantics_adds_failure_affects_ok() {
        let mut rep = Report::default();
        // Actor empty string triggers semantics failure
        let mut e = Map::new();
        e.insert("actor".to_string(), Value::String("".to_string()));
        e.insert("kind".to_string(), Value::String("assertion".to_string()));
        e.insert("state".to_string(), Value::String("some".to_string()));
        e.insert("claim_id".to_string(), Value::String("c1".to_string()));
        let entries = vec![e];
        semantics(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn adversarial_ok_unaffected_by_checked_field() {
        // Even if `checked` is manipulated to extreme values, `ok` depends only on `failures`.
        let mut rep = Report::default();
        // Populate with many successful checks to drive `checked` high without adding failures.
        for _ in 0..10_000 {
            let valid_entry = {
                let mut m = Map::new();
                m.insert("kind".to_string(), Value::String("assertion".to_string()));
                m.insert("schema".to_string(), Value::String("schema1".to_string()));
                m.insert("prev_hash".to_string(), Value::String("0".repeat(64)));
                m.insert("hash".to_string(), Value::String("1".repeat(64)));
                m.insert("recorded_at".to_string(), Value::String("2025-01-01T00:00:00Z".to_string()));
                m.insert("actor".to_string(), Value::String("alice".to_string()));
                m.insert("state".to_string(), Value::String("some".to_string()));
                m.insert("claim_id".to_string(), Value::String("claim1".to_string()));
                m
            };
            integrity(&[valid_entry], &mut rep);
            semantics(&[valid_entry], &mut rep);
        }
        // No failures were added, so ok must remain true regardless of `checked` magnitude.
        assert!(rep.ok());
    }
}
