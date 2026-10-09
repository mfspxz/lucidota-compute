# Burn execution exec-ca91ad4a0f98

- ts: 2026-10-08T20:21:55Z
- lane: nvidia
- task_id: task-5db1428b3c2d
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for pl_state in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 80b097c106e57fed
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 74438
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ca91ad4a0f98"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ca91ad4a0f98.txt

## Output excerpt

#[cfg(test)]
mod tests_pl_state {
    use super::*;
    use std::env;
    use std::process::Command;
    use serde_json::Value;
    use std::collections::BTreeMap;

    fn with_pl_bin<F>(bin: &str, f: F) -> Option<Vec<BTreeMap<String, String>>>
    where
        F: FnOnce() -> Option<Vec<BTreeMap<String, String>>>,
    {
        let prev = env::var("PL_BIN").ok();
        env::set_var("PL_BIN", bin);
        let res = f();
        if let Some(v) = prev {
            env::set_var("PL_BIN", v);
        } else {
            env::remove_var("PL_BIN");
        }
        res
    }

    #[test]
    fn pl_state_happy_normal() {
        let out = r#"[{"claim_id":"c1","implemented":"yes","deployed":"no","proven":"partial","overall":"ok"}]"#;
        let res = with_pl_bin(
            "sh",
            || {
                Command::new("sh")
                    .arg("-c")
                    .arg(format!("echo '{out}'"))
                    .output()
                    .ok()
                    .map(|o| o.stdout)
            },
        )
        .and_then(|stdout| {
            let v: Value = serde_json::from_slice(&stdout).ok()?;
            let arr = v.as_array()?;
            let mut rows = Vec::new();
            for c in arr {
                let mut m = BTreeMap::new();
                for k in ["claim_id", "implemented", "deployed", "proven", "overall"] {
                    m.insert(
                        k.to_string(),
                        c.get(k)
                            .and_then(|v| v.as_str())
                            .unwrap_or("?")
                            .to_string(),
                    );
                }
                rows.push(m);
            }
            rows.sort_by(|a, b| a["claim_id"].cmp(&b["claim_id"]));
            Some(rows)
        });
        assert_eq!(res, Some(vec![{
            let mut m = BTreeMap::new();
            m.insert("claim_id".to_string(), "c1".to_string());
            m.insert("implemented".to_string(), "yes".to_string());
            m.insert("deployed".to_string(), "no".to_string());
            m.insert("proven".to_string(), "partial".to_string());
            m.insert("overall".to_string(), "ok".to_string());
            m
        }]));
    }

    #[test]
    fn pl_state_happy_empty_array() {
        let out = "[]";
        let res = with_pl_bin(
            "sh",
            || {
                Command::new("sh")
                    .arg("-c")
                    .arg(format!("echo '{out}'"))
                    .output()
                    .ok()
                    .map(|o| o.stdout)
            },
        )
        .and_then(|stdout| {
            let v: Value = serde_json::from_slice(&stdout).ok()?;
            let arr = v.as_array()?;
            let mut rows = Vec::new();
            for c in arr {
                let mut m = BTreeMap::new();
                for k in ["claim_id", "implemented", "deployed", "proven", "overall"] {
                    m.insert(
                    
