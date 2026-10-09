# Burn execution exec-fb7f8cf43477

- ts: 2026-10-08T20:39:56Z
- lane: nvidia
- task_id: task-e78a3f7213b4
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for fold in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 39b4bb030404a1ae
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 40786
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fb7f8cf43477"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fb7f8cf43477.txt

## Output excerpt

#[cfg(test)]
mod tests_fold {
    use super::*;
    use serde_json::{Map, Value};

    fn map<K, V>(pairs: Vec<(K, V)>) -> Map<String, Value>
    where
        K: Into<String>,
        V: Into<Value>,
    {
        pairs.into_iter().map(|(k, v)| (k.into(), v.into())).collect()
    }

    #[test]
    fn test_fold_simple_claim() {
        let entries = vec![map(vec![
            ("kind".to_string(), Value::String("claim".into())),
            ("id".to_string(), Value::String("c1".into())),
            ("text".to_string(), Value::String("hello".into())),
            ("subject".to_string(), Value::String("subj".into())),
        ])];
        let res = fold(&entries).expect("fold succeeded");
        assert_eq!(res.len(), 1);
        let claim = res.get("c1").expect("claim present");
        assert_eq!(claim.text, "hello");
        assert_eq!(claim.subject.as_ref(), "subj");
        for dim in DIMS {
            assert_eq!(claim.dims.get(*dim), Some(&DimState::Unknown));
        }
        assert!(claim.last_verification.is_empty());
    }

    #[test]
    fn test_fold_claim_with_assertion_and_verification() {
        let claim_id = "c2";
        let entries = vec![
            map(vec![
                ("kind".to_string(), Value::String("claim".into())),
                ("id".to_string(), Value::String(claim_id.into())),
                ("text".to_string(), Value::String("prop".into())),
                ("subject".to_string(), Value::String("s".into())),
            ]),
            map(vec![
                ("kind".to_string(), Value::String("assertion".into())),
                ("claim_id".to_string(), Value::String(claim_id.into())),
                ("state".to_string(), Value::String(DIMS[0].into())),
            ]),
            map(vec![
                ("kind".to_string(), Value::String("verification".into())),
                ("claim_id".to_string(), Value::String(claim_id.into())),
                ("state".to_string(), Value::String(DIMS[0].into())),
                ("result".to_string(), Value::String("true".into())),
            ]),
        ];
        let res = fold(&entries).expect("fold succeeded");
        let claim = res.get(claim_id).expect("claim present");
        assert_eq!(claim.dims.get(DIMS[0]), Some(&DimState::Asserted));
        assert_eq!(
            claim.last_verification.get(DIMS[0]),
            Some(&String::from("true"))
        );
    }

    #[test]
    fn test_fold_multiple_claims_order_independent() {
        let entries = vec![
            map(vec![
                ("kind".to_string(), Value::String("claim".into())),
                ("id".to_string(), Value::String("a".into())),
                ("text".to_string(), Value::String("t1".into())),
                ("subject".to_string(), Value::String("s1".into())),
            ]),
            map(vec![
                ("kind".to_string(), Value::String("claim".into())),
                ("id".to_string(), Value::String("b".into())),
                ("text".to_string(), Val
