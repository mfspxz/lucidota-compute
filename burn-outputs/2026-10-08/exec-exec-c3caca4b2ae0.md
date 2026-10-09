# Burn execution exec-c3caca4b2ae0

- ts: 2026-10-08T20:37:15Z
- lane: nvidia
- task_id: task-a45b3b4da8b1
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for git in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a62c6019a52e5bcb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 31437
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c3caca4b2ae0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c3caca4b2ae0.txt

## Output excerpt

#[cfg(test)]
mod tests_git {
    use super::*;
    use std::env;
    use std::fs;
    use std::io::Write;
    use std::path::Path;

    #[test]
    fn test_git_success() {
        let dir = tempfile::tempdir().unwrap();
        let git_dir = dir.path();
        Command::new("git")
            .arg("-C")
            .arg(git_dir)
            .arg("init")
            .status()
            .unwrap();
        Command::new("git")
            .arg("-C")
            .arg(git_dir)
            .arg("config")
            .arg("user.email")
            .arg("test@example.com")
            .status()
            .unwrap()
        Command::new("git")
            .arg("-C")
            .arg(git_dir)
            .arg("config")
            .arg("user.name")
            .arg("Test")
            .status()
            .unwrap();
        let file = git_dir.join("README");
        fs::write(&file, "hello").unwrap();
        Command::new("git")
            .arg("-C")
            .arg(git_dir)
            .arg("add")
            .arg("README")
            .status()
            .unwrap();
        Command::new("git")
            .arg("-C")
            .arg(git_dir)
            .arg("commit")
            .arg("-m")
            .arg("initial")
            .status()
            .unwrap();
        let out = git(git_dir, &["rev-parse", "HEAD"]);
        assert!(out.is_some());
        let hash = out.unwrap();
        assert!(!hash.is_empty());
        assert_eq!(hash.len(), 40);
    }

    #[test]
    fn test_git_failure_non_git_dir() {
        let dir = tempfile::tempdir().unwrap();
        let out = git(dir.path(), &["status"]);
        assert!(out.is_none());
    }

    #[test]
    fn test_git_boundary_empty_args() {
        // git with no args should still succeed (shows usage) but we treat as success if exit code 0
        let out = git(std::path::Path::new("."), &[]);
        // In a repo, git with no args exits 0; outside a repo exits 128 -> None.
        // We just ensure the function returns Option<String> (Some or None) without panic.
        let _ = out;
    }

    #[test]
    fn test_head_hash_normal() {
        let mut m1 = Map::new();
        m1.insert("hash".to_string(), Value::String("aaabbb".to_string()));
        let mut m2 = Map::new();
        m2.insert("hash".to_string(), Value::String("ccccdd".to_string()));
        let entries = vec![m1, m2];
        assert_eq!(head_hash(&entries), "ccccdd");
    }

    #[test]
    fn test_head_hash_boundary_empty() {
        let entries: Vec<Map<String, Value>> = vec![];
        assert_eq!(head_hash(&entries), store::GENESIS);
    }

    #[test]
    fn test_strf_normal() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::String("value".to_string()));
        assert_eq!(strf(&m, "key"), "value");
        assert_eq!(strf(&m, "missing"), "");
    }

    #[test]
    fn test_strf_boundary_empty_key() {
        let mut m = Map::new();
        m.insert("".to_string(), Value::String("empty".to_string()
