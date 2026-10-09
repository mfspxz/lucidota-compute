# Burn execution exec-30afff041f9e

- ts: 2026-10-08T20:30:41Z
- lane: nvidia
- task_id: task-1320eb6791be
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for git in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5b61275a1e373abc
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25030
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-30afff041f9e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-30afff041f9e.txt

## Output excerpt

#[cfg(test)]
mod tests_git {
    use super::*;
    use std::env;
    use std::fs;
    use std::process::Command;

    fn setup_git_repo() -> std::path::PathBuf {
        let base = env::temp_dir().join(format!("test_git_{}", std::process::id()));
        fs::create_dir_all(&base).expect("create dir");
        Command::new("git")
            .arg("init")
            .arg(&base)
            .status()
            .expect("git init");
        base
    }

    #[test]
    fn test_git_happy_path() {
        let repo = setup_git_repo();
        let file = repo.join("README.md");
        fs::write(&file, "# hello").expect("write file");
        Command::new("git")
            .arg("-C")
            .arg(&repo)
            .arg("add")
            .arg("README.md")
            .status()
            .expect("git add");
        Command::new("git")
            .arg("-C")
            .arg(&repo)
            .arg("commit")
            .arg("-m")
            .arg("initial")
            .status()
            .expect("git commit");
        let out = git(&repo, &["rev-parse", "HEAD"]);
        assert!(out.is_some());
        let hash = out.expect("hash present");
        assert!(!hash.is_empty());
        assert_eq!(hash.len(), 40);
    }

    #[test]
    fn test_git_boundary_empty_repo() {
        let repo = setup_git_repo();
        let out = git(&repo, &["rev-parse", "HEAD"]);
        assert!(out.is_none());
    }

    #[test]
    fn test_git_boundary_subdir() {
        let repo = setup_git_repo();
        let sub = repo.join("sub");
        fs::create_dir_all(&sub).expect("create subdir");
        let file = sub.join("test.txt");
        fs::write(&file, "data").expect("write file");
        Command::new("git")
            .arg("-C")
            .arg(&repo)
            .arg("add")
            .arg("sub/test.txt")
            .status()
            .expect("git add sub");
        Command::new("git")
            .arg("-C")
            .arg(&repo)
            .arg("commit")
            .arg("-m")
            .arg("add sub")
            .status()
            .expect("git commit sub");
        let out = git(&sub, &["rev-parse", "HEAD"]);
        assert!(out.is_some());
        let hash = out.expect("hash");
        assert!(!hash.is_empty());
    }

    #[test]
    fn test_git_error_invalid_dir() {
        let nonexistent = env::temp_dir().join("definitely_not_a_dir_12345");

