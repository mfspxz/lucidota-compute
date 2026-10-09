# Burn execution exec-9bf5a8dc444e

- ts: 2026-10-08T20:14:47Z
- lane: nvidia
- task_id: task-36153c6cebbb
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for semantics in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 20b833a6e70cbffd
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27038
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9bf5a8dc444e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9bf5a8dc444e.txt

## Output excerpt

#[cfg(test)]
mod tests_semantics {
    use super::*;
    use std::collections::HashMap;

    fn make_map(pairs: Vec<(String, Value)>) -> Map<String, Value> {
        pairs.into_iter().collect()
    }

    fn entry(
        actor: &str,
        kind: &str,
        state: &str,
        claim_id: &str,
        result: Option<&str>,
    ) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("actor".to_string(), Value::String(actor.to_string()));
        m.insert("kind".to_string(), Value::String(kind.to_string()));
        m.insert("state".to_string(), Value::String(state.to_string()));
        m.insert("claim_id".to_string(), Value::String(claim_id.to_string()));
        if let Some(r) = result {
            m.insert("result".to_string(), Value::String(r.to_string()));
        }
        m
    }

    #[test]
    fn happy_path_assertion_then_verification() {
        let mut rep = Report::new();
        let entries = vec![
            entry("alice", "assertion", "dim1", "c1", None),
            entry("bob", "verification", "dim1", "c1", Some("pass")),
        ];
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 2);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn happy_path_empty
