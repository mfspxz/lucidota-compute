# Burn execution exec-3412b466d10c

- ts: 2026-10-08T20:40:50Z
- lane: nvidia
- task_id: task-e77af0203a2a
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for read_strict in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 872bf6ce0aae775d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26163
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3412b466d10c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3412b466d10c.txt

## Output excerpt

#[cfg(test)]
mod tests_read_strict {
    use super::{read_strict, StoreError};
    use std::env;
    use std::fs::{self, File};
    use std::io::Write;
    use std::path::Path;

    fn with_temp_dir<F>(kind: &str, content: &str, mut f: F)
    where
        F: FnMut() -> Result<Vec<super::serde_json::Map<String, super::serde_json::Value>>, StoreError>,
    {
        let temp_dir = env::temp_dir().join(format!("lucidota_test_{}", std::process::id()));
        let _ = fs::remove_dir_all(&temp_dir);
        fs::create_dir_all(&temp_dir).expect("create temp dir");
        let _ = env::set_current_dir(&temp_dir);
        let mut file = File::create(kind).expect("create test file");
        file.write_all(content.as_bytes()).expect("write content");
        let result = f();
        let _ = env::set_current_dir(env::temp_dir());
        let _ = fs::remove_dir_all(&temp_dir);
        result.expect("test closure succeeded");
    }

    #[test]
    fn read_strict_empty_file_returns_empty() {
        with_temp_dir("constitution", "", || read_strict("constitution"));
    }

    #[test]
    fn read_strict_single_valid_line() {
        let json = r#"{"schema":1,"id":"i1","statement":"s","scope":"sc","authority":"auth","enforcement_point":"ep","violation_behavior":"vb","evidence_method":"em","severity":"sev","status":"st"}"#;
        with_temp_dir("constitution", json, || {
            let out = read_strict("constitution")?;
            assert_eq!(out.len(), 1);
            let m = &out[0];
            assert_eq!(m.get("id").and_then(|v| v.as_str()), Some("i1"));
            Ok(())
        });
    }

    #[test]
    fn read_strict_multiple_valid_lines() {
        let line1 = r#"{"schema":2,"id":"i1","statement":"s","scope":"sc","authority":"auth","enforcement_point":"ep","violation_behavior":"vb","evidence_method":"em","severity":"sev","status":"st"}"#;
        let line2 = r#"{"schema":2,"id":"i2","statement":"s2","scope":"sc2","authority":"auth2","enforcement_point":"ep2","violation_behavior":"vb2","evidence_method":"em2","severity":"sev2","status":"st2"}"#;
        let content = format!("{}\n{}\n", line1, line2);
        with_temp_dir("constitution", &content, || {
            let out = read_strict("constitution")?;
            assert_eq!(out.len(), 2);
            assert_eq!(out[0].get("id").and_then(|v| v.as_str()), Some("i1"));
            assert_eq!(out[1].get("id").and_then(|v| v.as_str()), Some("i2"));
            Ok(())
        });
    }

    #[test]
    fn read_strict_missing_file_returns_empty() {
        // Ensure file does not exist
        let temp_dir = env::temp_dir().join(format!("lucidota_test_{}", std::process::id()));
        let _ = fs::remove_dir_all(&temp_dir);
        let _ = env::set_current_dir(&temp_dir);
        let out = read_strict("nonexistent_kind").expect("should succeed");
        let _ = env::set_current_dir(env::temp_dir());
        let _ = fs::remove_dir_all(&temp_dir);
        assert_eq!(out.len(), 0);
    }

    #[test]
  
