# Burn execution exec-0c30bc2f0975

- ts: 2026-10-08T20:30:20Z
- lane: nvidia
- task_id: task-dd9c7456af2a
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for read_gates in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1f52f985970b7168
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 57748
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0c30bc2f0975"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0c30bc2f0975.txt

## Output excerpt

#[cfg(test)]
mod tests_read_gates {
    use super::*;
    use crate::audit::Report;
    use serde_json::json;

    fn entry(kind: &str, id: &str, text: &str) -> crate::Map<String, crate::Value> {
        let mut m = crate::Map::new();
        m.insert("kind".into(), json!(kind));
        m.insert("id".into(), json!(id));
        m.insert("text".into(), json!(text));
        m
    }

    #[test]
    fn happy_path_empty() {
        let entries: Vec<crate::Map<String, crate::Value>> = vec![];
        let mut rep = Report::default();
        read_gates(&entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn happy_path_single_valid() {
        let entries = vec![entry("claim", "a", "foo")];
        let mut rep = Report::default();
        read_gates(&entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn happy_path_multiple_mixed() {
        let entries = vec![
            entry("claim", "x", "one"),
            entry("claim", "y", "two"),
            entry("observation", "z", "three"),
        ];
        let mut rep = Report::default();
        read_gates(&entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn error_path_missing_kind() {
        let mut m = crate::Map::new();
        m.insert("id".into(), json!("bad"));
        m.insert("text".into(), json!("text"));
        let entries = vec![m];
        let mut rep = Report::default();
        read_gates(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn error_path_integrity_fails_on_duplicate_id_different_kind() {
        let entries = vec![
            entry("claim", "dup", "first"),
            entry("observation", "dup", "second"),
        ];
        let mut rep = Report::default();
        read_gates(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn adversarial_huge_input() {
        let mut entries = Vec::with_capacity(10_000);
        for i in 0..10_000 {
            entries.push(entry(
                if i % 2 == 0 { "claim" } else { "observation" },
                &format!("id{}", i),
                &format!("text{}", i),
            ));
        }
        let mut rep = Report::default();
        read_gates(&entries, &mut rep);
        // Should not panic; we just ensure it finishes.
        // No assertion on ok() because content may trigger failures; we only check no panic.
    }
}
