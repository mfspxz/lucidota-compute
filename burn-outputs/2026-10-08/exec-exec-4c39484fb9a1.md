# Burn execution exec-4c39484fb9a1

- ts: 2026-10-08T21:02:25Z
- lane: nvidia
- task_id: task-e3d4b2ec829d
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for cmd_claim in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1ee0b7fe2ffd19d9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 33981
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4c39484fb9a1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4c39484fb9a1.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_cmd_claim {
    use super::*;
    use std::collections::BTreeMap;
    use std::fs::{self, OpenOptions, Permissions};
    use std::io::{self, Write};
    use std::path::PathBuf;
    use tempfile::TempDir;

    type Map = serde_json::Map<String, serde_json::Value>;

    fn setup_ledger(dir: &TempDir, entries: Vec<Map>) -> io::Result<()> {
        let path = dir.path().join("ledger.json");
        let mut file = fs::File::create(&path)?;
        let json = serde_json::to_string_pretty(&entries)?;
        file.write_all(json.as_bytes())?;
        Ok(())
    }

    fn make_kv(id: &str, text: &str, subject: Option<&str>, tags: Option<&str>) -> BTreeMap<String, String> {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), id.into());
        kv.insert("text".into(), text.into());
        if let Some(s) = subject {
            kv.insert("subject".into(), s.into());
        }
        if let Some(t) = tags {
            kv.insert("tags".into(), t.into());
        }
        kv
    }

    #[test]
    fn happy_path_no_existing_claim() {
        let tmp = TempDir::new().expect("temp dir");
        let _orig = env::set_current_dir(tmp.path()).ok();
        setup_ledger(&tmp, vec![]).expect("write ledger");
        let kv = make_kv("claim1", "first text", Some("subj"), None
