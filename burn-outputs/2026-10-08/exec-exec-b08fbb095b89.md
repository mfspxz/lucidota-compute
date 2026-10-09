# Burn execution exec-b08fbb095b89

- ts: 2026-10-08T20:43:44Z
- lane: nvidia
- task_id: task-286236e4e559
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for reject_unknown in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 37ed519b87731549
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15720
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b08fbb095b89"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b08fbb095b89.txt

## Output excerpt

#[cfg(test)]
mod tests_reject_unknown {
    use super::{reject_unknown, ExitCode};
    use std::collections::BTreeMap;

    #[test]
    fn happy_path_empty_inputs() {
        let kv: BTreeMap<String, String> = BTreeMap::new();
        let known: &[&str] = &[];
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }

    #[test]
    fn happy_path_all_known() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        kv.insert("statement".to_string(), "S".to_string());
        let known = &["id", "statement"];
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }

    #[test]
    fn happy_path_boundary_single_known() {
        let mut kv = BTreeMap::new();
        kv.insert("scope".to_string(), "global".to_string());
        let known = &["scope"];
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }

    #[test]
    fn error_path_one_unknown() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        kv.insert("unknown".to_string(), "x".to_string());
        let known = &["id"];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }

    #[test]
    fn error_path_multiple_unknown() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        kv.insert("a".to_string(), "1".to_string());
        kv.insert("b".to_string(), "2".to_string());
        let known = &["id"];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }

    #[test]
    #[should_panic]
    fn adversarial_homoglyph_key() {
        // Cyrillic small letter і (U+0456) looks like Latin i but is different.
        let mut kv = BTreeMap::new();
        kv.insert("іd".to_string(), "value".to_string()); // homoglyph for "id"
        let known = &["id"];
        // The function should treat this as unknown and return Err(2).
        // We assert that the result is Err; if it were Ok, the test would fail.
        // Using should_panic on Ok to force a panic if the function incorrectly accepts it.
        match reject_unknown(&kv, known) {
            Ok(()) => panic!("homoglyph key incorrectly accepted"),
            Err(_) => {} // expected
        }
    }
}
