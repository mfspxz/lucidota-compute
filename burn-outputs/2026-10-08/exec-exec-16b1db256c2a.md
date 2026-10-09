# Burn execution exec-16b1db256c2a

- ts: 2026-10-08T20:20:08Z
- lane: nvidia
- task_id: task-5f98b78ed79e
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for fold in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: add008db185a7ebb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14692
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-16b1db256c2a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-16b1db256c2a.txt

## Output excerpt

#[cfg(test)]
mod tests_fold {
    use super::*;
    use serde_json::{Map, Value};

    fn kv<S: Into<String>, V: Into<Value>>(k: S, v: V) -> (String, Value) {
        (k.into(), v.into())
    }

    fn entry(kind: &'static str, fields: Vec<(String, Value)>) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("kind".into(), Value::String(kind.into()));
        for (k, v) in fields {
            m.insert(k, v);
        }
        m
    }

    #[test]
    fn happy_path_single_claim() {
        let entries = vec![entry(
            "claim",
            vec![
                kv("id", "c1"),
                kv("text", "Claim text"),
                kv("subject", "Subject A"),
            ],
        )];
        let res = fold(&entries).expect("fold succeeded");
        assert_eq!(res.len(), 1);
        let claim = res.get("c1").expect("claim present");
        assert_eq!(claim.text, "Claim text");
        assert_eq!(claim.subject.as_ref(), "Subject A");
        for dim in DIMS {
            assert_eq!(claim.dims.get(dim).unwrap(), &DimState::Unknown);
        }
    }

    #[test]
    fn happy_path_multiple_claims() {
        let entries = vec![
            entry(
                "claim",
                vec![kv("id", "c1"), kv("text", "T1"), kv("subject", "S1")],
            ),
            entry(
                "claim",
                vec![kv("id", "c2"), kv("text", "T2"), kv("subject", "S2")],
            ),
        ];
        let res = fold(&entries).expect("fold succeeded");
        assert_eq!(res.len(), 2);
        assert!(res.contains_key("c1"));
        assert!(res.contains_key("c2"));
    }

    #[test]
    fn happy_path_assertion_updates_dim() {
        let entries = vec![
            entry(
                "claim",
                vec![kv("id", "c1"), kv("text", "T"), kv("subject", "S")],
            ),
            entry(
                "assertion",
                vec![kv("claim_id", "c1"), kv("state", "relevance")],
            ),
        ];
        let res = fold(&entries).expect("fold succeeded");
        let claim = res.get("c1").expect("claim");
        assert_eq!(claim.dims.get("relevance").unwrap(), &DimState::Asserted);
        // other dims stay Unknown
        for dim in DIMS.iter().filter(|&d| *d != "relevance") {
            assert_eq!(claim.dims.get(*dim).unwrap(), &DimState::Unknown);
        }
    }

    #[test]
    #[should_panic]
    fn error_path_duplicate_claim_different_text() {
        let entries = vec![
            entry(
                "claim",
                vec![kv("id", "c1"), kv("text", "T1"), kv("subject", "S")],
            ),
            entry(
                "claim",
                vec![kv("id", "c1"), kv("text", "T2"), kv("subject", "S")],
            ),
        ];
        fold(&entries).expect_err("should error on duplicate claim");
    }

    #[test]
    #[should_panic]
    fn error_path_orphan_assertion() {
        let entries = vec![entry(
            "assertion",
            vec!
