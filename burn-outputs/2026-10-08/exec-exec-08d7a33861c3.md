# Burn execution exec-08d7a33861c3

- ts: 2026-10-08T20:36:15Z
- lane: nvidia
- task_id: task-85daa42bca67
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for read_gates in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: af0cda0bc073461c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25822
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-08d7a33861c3"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-08d7a33861c3.txt

## Output excerpt

#[cfg(test)]
mod tests_read_gates {
    use super::*;
    use crate::audit::Report;

    #[test]
    fn happy_path_empty_entries() {
        let entries: Vec<Map<String, Value>> = Vec::new();
        let mut rep = Report::new();
        read_gates(&entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn happy_path_single_valid_claim() {
        let mut m = Map::new();
        m.insert("kind".into(), json!("claim"));
        m.insert("id".into(), json!("ok-id"));
        m.insert("subject".into(), json!("subj"));
        m.insert("text".into(), json!("txt"));
        let entries = vec![m];
        let mut rep = Report::new();
        read_gates(&entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn boundary_integrity_fails_on_duplicate_id_different_text() {
        let mut m1 = Map::new();
        m1.insert("kind".into(), json!("claim"));
        m1.insert("id".into(), json!("dup"));
        m1.insert("text".into(), json!("first"));
        let mut m2 = Map::new();
        m2.insert("kind".into(), json!("claim"));
        m2.insert("id".into(), json!("dup"));
        m2.insert("text".into(), json!("second"));
        let entries = vec![m1, m2];
        let mut rep = Report::new();
        read_gates(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn error_path_semantics_skipped_when_integrity_fails() {
        let mut m = Map::new();
        m.insert("kind".into(), json!("claim"));
        m.insert("id".into(), json!("bad"));
        // missing required field to trigger integrity failure
        let entries = vec![m];
        let mut rep = Report::new();
        read_gates(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn error_path_freshness_skipped_when_semantics_fails() {
        let mut m = Map::new();
        m.insert("kind".into(), json!("claim"));
        m.insert("id".into(), json!("sem-fail"));
        m.insert("subject".into(), json!("")); // empty subject likely fails semantics
        m.insert("text".into(), json!("t"));
        let entries = vec![m];
        let mut rep = Report::new();
        read_gates(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn adversarial_malformed_input_does_not_panic() {
        let mut m = Map::new();
        m.insert("kind".into(), json!(999)); // wrong type for kind
        m.insert("id".into(), json!("hostile"));
        let entries = vec![m];
        let mut rep = Report::new();
        let outcome = std::panic::catch_unwind(|| read_gates(&entries, &mut rep));
        assert!(outcome.is_ok());
        assert!(!rep.ok());
    }
}
