# Burn execution exec-c8b1ba0bb650

- ts: 2026-10-08T20:36:20Z
- lane: nvidia
- task_id: task-629e3d15d3a6
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for fold in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6cd25645bf9e4c9b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19205
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c8b1ba0bb650"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c8b1ba0bb650.txt

## Output excerpt

#[cfg(test)]
mod tests_fold {
    use super::{fold, Claim, DimState, DIMS, Map, Value};

    fn obj(pairs: (&'static str, Value)[]) -> Map<String, Value> {
        Map::from_iter(pairs.iter().cloned())
    }

    #[test]
    fn happy_path_single_claim() {
        let entries = vec![obj([
            ("kind", Value::String("claim".into())),
            ("id", Value::String("c1".into())),
            ("text", Value::String("hello".into())),
            ("subject", Value::String("s1".into())),
        ])];
        let res = fold(&entries).expect("fold should succeed");
        assert_eq!(res.len(), 1);
        let claim = res.get("c1").expect("claim c1 present");
        assert_eq!(claim.text, "hello");
        assert_eq!(claim.subject, "s1");
        for dim in DIMS {
            assert_eq!(claim.dims.get(dim).unwrap(), &DimState::Unknown);
        }
    }

    #[test]
    fn happy_path_multiple_claims() {
        let entries = vec![
            obj([
                ("kind", Value::String("claim".into())),
                ("id", Value::String("c1".into())),
                ("text", Value::String("t1".into())),
                ("subject", Value::String("subj".into())),
            ]),
            obj([
                ("kind", Value::String("claim".into())),
                ("id", Value::String("c2".into())),
                ("text", Value::String("t2".into())),
                ("subject", Value::String("subj2".into())),
            ]),
        ];
        let res = fold(&entries).expect("fold should succeed");
        assert_eq!(res.len(), 2);
        assert!(res.contains_key("c1"));
        assert!(res.contains_key("c2"));
    }

    #[test]
    fn happy_path_assertion_updates_dim() {
        let entries = vec![
            obj([
                ("kind", Value::String("claim".into())),
                ("id", Value::String("c1".into())),
                ("text", Value::String("text".into())),
                ("subject", Value::String("subj".into())),
            ]),
            obj([
                ("kind", Value::String("assertion".into())),
                ("claim_id", Value::String("c1".into())),
                ("state", Value::String("authenticity".into())),
            ]),
        ];
        let res = fold(&entries).expect("fold should succeed");
        let claim = res.get("c1").expect("claim present");
        assert_eq!(claim.dims.get("authenticity").unwrap(), &DimState::Asserted);
    }

    #[test]
    fn error_path_duplicate_claim_different_text()
