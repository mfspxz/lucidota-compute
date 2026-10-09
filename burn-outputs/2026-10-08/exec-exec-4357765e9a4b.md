# Burn execution exec-4357765e9a4b

- ts: 2026-10-08T20:07:26Z
- lane: nvidia
- task_id: task-001520c671fa
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for wrap in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 476a3d81ff13c8d6
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 10819
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4357765e9a4b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4357765e9a4b.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_wrap {
    use super::{wrap, STATUSES, ENV_VERSION, canon};
    use serde_json::{Map, Value};

    fn basic_payload() -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("foo".into(), Value::String("bar".into()));
        m
    }

    #[test]
    fn wrap_happy_path_minimal() {
        let actor = "alice";
        let claim_id = "c1";
        let status = STATUSES[0]; // first allowed status
        let payload = basic_payload();
        let prev_hash = "0".repeat(64);
        let ts = "2024-01-01T00:00:00Z";

        let env = wrap(actor, claim_id, status, payload, prev_hash, ts).expect("wrap succeeded");
        assert_eq!(env.get("env").and_then(Value::as_str), Some(ENV_VERSION));
        assert_eq!(env.get("actor").and_then(Value::as_str), Some(actor));
        assert_eq!(env.get("claim_id").and_then(Value::as_str), Some(claim_id));
        assert_eq!(env.get("status").and_then(Value::as_str), Some(status));
        assert_eq!(env.get("prev_hash").and_then(Value::as_str), Some(prev_hash));
        assert_eq!(env.get("ts").and_then(Value::as_str), Some(ts));
        // seal should be present and be a string
        assert!(env.get("seal").and_then(Value::as_str).is_some());
    }

    #[test]
    fn wrap_happy_path_boundary_statuses() {
        let actor = "bob";
        let claim_id = "c2";
        let payload = Map::new(); // empty payload
        let prev_hash = "1".repeat(64);
        let ts = "2024-12-31T23:59:59Z";

        for &status in &[STATUSES[0], STATUSES[STATUSES.len() - 1]] {
            let env = wrap(actor, claim_id, status, payload.clone(), prev_hash, ts)
                .expect("wrap with boundary status");
            assert_eq!(env.get("status").and_then(Value::as_str), Some(status));
        }
    }

    #[test]
    fn wrap_happy_path_large_payload() {
        let actor = "large";
        let claim_id = "big";
        let status = STATUSES[STATUSES.len() / 2];
        let mut payload = Map::new();
        for i in 0..1000 {
            payload.insert(format!("key{i}"), Value::Number(serde_json::Number::from(i)));
        }
        let prev_hash = "a".repeat(64);
        let ts = "2025-06-15T12:00:00Z";

        let env = wrap(actor, claim_id, status, payload, prev_hash, ts).expect("wrap large payload");
        // verify seal matches recomputed seal (tamper‑evidence)
        let seal = env.get("seal").and_then(Value::as_str).expect("
