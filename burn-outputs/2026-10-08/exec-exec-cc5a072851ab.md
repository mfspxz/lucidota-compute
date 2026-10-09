# Burn execution exec-cc5a072851ab

- ts: 2026-10-08T20:46:11Z
- lane: nvidia
- task_id: task-ea2a8988ff2c
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for fold in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 930f783d3765c9bf
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28312
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-cc5a072851ab"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-cc5a072851ab.txt

## Output excerpt

#[cfg(test)]
mod tests_fold {
    use super::*;
    use std::collections::BTreeMap;

    fn m<K, V>(pairs: Vec<(K, V)>) -> BTreeMap<K, V>
    where
        K: std::cmp::Ord,
    {
        pairs.into_iter().collect()
    }

    #[test]
    fn test_fold_happy_path_single_claim() {
        let mut entries = Vec::new();
        // claim
        entries.push(m(vec![
            ("kind".to_string(), Value::String("claim".to_string())),
            ("id".to_string(), Value::String("c1".to_string())),
            ("text".to_string(), Value::String("Foo".to_string())),
            ("subject".to_string(), Value::String("bar".to_string())),
        ]));
        // assertion presence -> Asserted
        entries.push(m(vec![
            ("kind".to_string(), Value::String("assertion".to_string())),
            ("claim_id".to_string(), Value::String("c1".to_string())),
            ("state".to_string(), Value::String("presence".to_string())),
        ]));
        // verification presence -> result true
        entries.push(m(vec![
            ("kind".to_string(), Value::String("verification".to_string())),
            ("claim_id".to_string(), Value::String("c1".to_string())),
            ("state".to_string(), Value::String("presence".to_string())),
            ("result".to_string(), Value::String("true".to_string())),
        ]));

        let res = fold(&entries);
        assert!(res.is_ok());
        let claims = res.unwrap();
        assert_eq!(claims.len(), 1);
        let claim = claims.get("c1").unwrap();
        assert_eq!(claim.text, "Foo");
        assert_eq!(claim.dims.get("presence"), Some(&DimState::Asserted));
        assert_eq!(claim.last_verification.get("presence"), Some(&String::from("true")));
    }

    #[test]
    fn test_fold_happy_path_multiple_claims() {
        let mut entries = Vec::new();
        // claim A
        entries.push(m(vec![
            ("kind".to_string(), Value::String("claim".to_string())),
            ("id".to_string(), Value::String("a".to_string())),
            ("text".to_string(), Value::String("A".to_string())),
            ("subject".to_string(), Value::String("".to_string())),
        ]));
        // claim B
        entries.push(m(vec![
            ("kind".to_string(), Value::String("claim".to_string())),
            ("id".to_string(), Value::String("b".to_string())),
            ("text".to_string(), Value::String("B".to_string())),
            ("subject".to_string(), Value::String("".to_string())),
        ]));
        // assertion on A
        entries.push(m(vec![
            ("kind".to_string(), Value::String("assertion".to_string())),
            ("claim_id".to_string(), Value::String("a".to_string())),
            ("state".to_string(), Value::String("integrity".to_string())),
        ]));
        // verification on B
        entries.push(m(vec![
            ("kind".to_string(), Value::String("verification".to_string())),
            ("claim_id".to_string(), Value::String("b".to_string())),
            ("state"
