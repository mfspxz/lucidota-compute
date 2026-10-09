# Burn execution exec-ff2fbd84853f

- ts: 2026-10-08T20:19:13Z
- lane: nvidia
- task_id: task-01bc3bfdff67
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for integrity in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 82659100db255feb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27829
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ff2fbd84853f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ff2fbd84853f.txt

## Output excerpt

#[cfg(test)]
mod tests_integrity {
    use super::{integrity, Report, Map, Value};

    fn entry(
        kind: &str,
        schema: &str,
        prev_hash: &str,
        hash: &str,
        recorded_at: &str,
        claim_id: Option<&str>,
        state: Option<&str>,
        actor: Option<&str>,
    ) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("kind".to_string(), Value::String(kind.to_string()));
        m.insert("schema".to_string(), Value::String(schema.to_string()));
        m.insert("prev_hash".to_string(), Value::String(prev_hash.to_string()));
        m.insert("hash".to_string(), Value::String(hash.to_string()));
        m.insert("recorded_at".to_string(), Value::String(recorded_at.to_string()));
        if let Some(v) = claim_id {
            m.insert("claim_id".to_string(), Value::String(v.to_string()));
        }
        if let Some(v) = state {
            m.insert("state".to_string(), Value::String(v.to_string()));
        }
        if let Some(v) = actor {
            m.insert("actor".to_string(), Value::String(v.to_string()));
        }
        m
    }

    #[test]
    fn integrity_happy_path_empty() {
        let entries: Vec<Map<String, Value>> = vec![];
        let mut rep = Report::default();
        integrity(&entries, &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn integrity_happy_path_single_valid() {
        let entries = vec![entry(
            "assertion",
            "test_schema",
            "0000000000000000000000000000000000000000000000000000000000000000",
            "1111111111111111111111111111111111111111111111111111111111111111",
            "2025-01-01T00:00:00Z",
            Some("claim1"),
            Some("dim1"),
            Some("actor1"),
        )];
        let mut rep = Report::default();
        integrity(&entries, &mut rep);
        assert_eq!(rep.checked, 1);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn integrity_happy_path_boundary_large() {
        let mut entries = Vec::with_capacity(1000);
        let mut prev_hash = "0000000000000000000000000000000000000000000000000000000000000000".to_string();
        for i in 0..1000 {
            let hash = format!("{:064x}", i as u64);
            entries.push(entry(
                "assertion",
                "test_schema",
                &prev_hash,
                &hash,
                "2025-01-01T00:00:00Z",
                Some(&format!("claim{}", i)),
                Some("dim1"),
                Some("actor1"),
            ));
            prev_hash = hash;
        }
        let mut rep = Report::default();
        integrity(&entries, &mut rep);
        assert_eq!(rep.checked, 1000);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn integrity_error_path_missing_key() {
        let mut m = Map::new();
        m.insert("schema".to_string(), Value::String("s".into()));
        m.insert("prev_hash".to_string(), Val
