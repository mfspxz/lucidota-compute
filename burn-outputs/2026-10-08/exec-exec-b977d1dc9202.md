# Burn execution exec-b977d1dc9202

- ts: 2026-10-08T21:11:16Z
- lane: nvidia
- task_id: task-5227ed777582
- kind: testgen_rs (round 16)
- objective: generate 6 unit tests for create in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: eb39af5007786f23
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25467
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b977d1dc9202"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b977d1dc9202.txt

## Output excerpt

#[cfg(test)]
mod tests_create {
    use super::*;
    use serde_json::{Value, Map};

    fn make_entry(id: &str, claim_id: &str, hash: &str, implemented: bool, deployed: bool, proven: bool) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("id".into(), Value::String(id.into()));
        m.insert("claim_id".into(), Value::String(claim_id.into()));
        m.insert("hash".into(), Value::String(hash.into()));
        let mut dims = Map::new();
        dims.insert("implemented".into(), Value::String(if implemented { "true" } else { "false" }.into()));
        dims.insert("deployed".into
