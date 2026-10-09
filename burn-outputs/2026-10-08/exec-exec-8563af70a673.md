# Burn execution exec-8563af70a673

- ts: 2026-10-08T20:12:25Z
- lane: nvidia
- task_id: task-2d1d7be98aca
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for load in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f08ee38189ef69c8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26218
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8563af70a673"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8563af70a673.txt

## Output excerpt

#[cfg(test)]
mod tests_load {
    use super::*;
    use serde_json::{json, Value};
    use std::fs;
    use std::io::Write;
    use std::process::ExitCode;

    fn setup_ledger(content: &str) -> std::io::Result<()> {
        let mut file = fs::File::create("ledger.json")?;
        file.write_all(content.as_bytes())?;
        Ok(())
    }

    fn teardown_ledger() {
        let _ = fs::remove_file("ledger.json");
    }

    #[test]
    fn load_empty_ledger() {
        let _ = setup_ledger("[]");
        let res = load();
        teardown_ledger();
        assert!(res.is_ok());
        let vec = res.expect("ok");
        assert_eq!(vec.len(), 0);
    }

    #[test]
    fn load_single_entry() {
        let entry = json!({
            "kind": "claim",
            "id": "abc",
            "subject": "test",
            "text": "hello"
        });
        let content = json!([entry]).to_string();
        let _ = setup_ledger(&content);
        let res = load();
        teardown_ledger();
        assert!(res.is_ok());
        let vec = res.expect("ok");
        assert_eq!(vec.len(), 1);
        let map = &vec[0];
        assert_eq!(map.get("kind").and_then(|v| v.as_str()), Some("claim"));
        assert_eq!(map.get("id").and_then(|v| v.as_str()), Some("abc"));
        assert_eq!(map.get("subject").and_then(|v| v.as_str()), Some("test"));
        assert_eq!(map.get("text").and_then(|v| v.as_str()), Some("hello"));
    }

    #[test]
    fn load_multiple_entries() {
        let mut arr = Vec::new();
        for i in 0..5 {
            let entry = json!({
                "kind": "claim",
                "id": format!("id{}", i),
                "subject": "",
                "text": "",
            });
            arr.push(entry);
        }
        let content = json!(arr).to_string();
        let _ = setup_ledger(&content);
        let res = load();
        teardown_ledger();
        assert!(res.is_ok());
        let vec = res.expect("ok");
        assert_eq!(vec.len(), 5);
        for (i, m) in vec.iter().enumerate() {
            assert_eq!(m.get("id").and_then(|v| v.as_str()), Some(&format!("id{}", i)));
        }
    }

    #[test]
    fn load_file_not_found() {
        teardown_ledger();
        let res = load();
        assert!(res.is_err());
        assert_eq!(res.err(), Some(ExitCode::from(3)));
    }

    #[test]
    fn load_malformed_json() {
        let _ = setup
