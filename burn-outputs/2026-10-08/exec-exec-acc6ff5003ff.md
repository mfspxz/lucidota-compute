# Burn execution exec-acc6ff5003ff

- ts: 2026-10-08T21:00:20Z
- lane: nvidia
- task_id: task-705ce06ec2ab
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for read_strict in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 856b54a6f1e25fd6
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28043
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-acc6ff5003ff"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-acc6ff5003ff.txt

## Output excerpt

#[cfg(test)]
mod tests_read_strict {
    use std::collections::HashMap;
    use std::env;
    use std::fs;
    use std::io::Write;
    use std::path::PathBuf;

    use canon::store::{read_strict, StoreError, SCHEMA_MIN_READ, SCHEMA};

    fn with_temp_dir<F>(kind: &str, mut f: F)
    where
        F: FnMut(PathBuf),
    {
        let temp_dir = env::temp_dir();
        let dir = temp_dir.join(format!("canon_test_{}", rand::random::<u64>()));
        fs::create_dir_all(&dir).expect("create temp dir");
        let _ = env::set_current_dir(&dir);
        let path = dir.join(kind);
        f(path);
        let _ = env::set_current_dir(temp_dir);
        let _ = fs::remove_dir_all(dir);
    }

    #[test]
    fn happy_path_empty_file() {
        with_temp_dir("constitution", |path| {
            fs::File::create(&path).expect("create file");
            let res = read_strict("constitution");
            assert!(res.is_ok());
            assert_eq!(res.unwrap().len(), 0);
        });
    }

    #[test]
    fn happy_path_single_valid_line() {
        let line = r#"{"schema":2,"id":"x1","statement":"stmt","scope":"g","authority":"a","enforcement_point":"ep","violation_behavior":"vb","evidence_method":"em","severity":"high","status":"active"}"#;
        with_temp_dir("constitution", |path| {
            let mut f = fs::File::create(&path).expect("create file");
            writeln!(f, "{}", line).expect("write line");
            let res = read_strict("constitution");
            assert!(res.is_ok());
            let vec = res.unwrap();
            assert_eq!(vec.len(), 1);
            let map = &vec[0];
            assert_eq!(map.get("id").and_then(|v| v.as_str()), Some("x1"));
            assert_eq!(map.get("schema").and_then(|v| v.as_i64()), Some(2));
        });
    }

    #[test]
    fn happy_path_multiple_lines() {
        let line1 = r#"{"schema":2,"id":"i1","statement":"s1","scope":"sc1","authority":"au1","enforcement_point":"ep1","violation_behavior":"vb1","evidence_method":"em1","severity":"low","status":"inactive"}"#;
        let line2 = r#"{"schema":2,"id":"i2","statement":"s2","scope":"sc2","authority":"au2","enforcement_point":"ep2","violation_behavior":"vb2","evidence_method":"em2","severity":"medium","status":"active"}"#;
        with_temp_dir("constitution", |path| {
            let mut f = fs::File::create(&path).expect("create file");
            writeln!(f, "{}", line1).expect("write line1");
            writeln!(f, "{}", line2).expect("write line2");
            let res = read_strict("constitution");
            assert!(res.is_ok());
            let vec = res.unwrap();
            assert_eq!(vec.len(), 2);
            assert_eq!(vec[0].get("id").and_then(|v| v.as_str()), Some("i1"));
            assert_eq!(vec[1].get("id").and_then(|v| v.as_str()), Some("i2"));
        });
    }

    #[test]
    fn error_path_file_not_found() {
        // Ensure no file exists
        let _ = env::set_current_dir(env::temp_dir());
        let res = re
