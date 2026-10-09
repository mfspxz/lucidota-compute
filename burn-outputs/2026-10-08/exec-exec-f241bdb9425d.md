# Burn execution exec-f241bdb9425d

- ts: 2026-10-08T20:20:50Z
- lane: nvidia
- task_id: task-47eb8fd2f446
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for git in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9f2f8100e67b2acc
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14991
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f241bdb9425d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f241bdb9425d.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_git {
    use super::*;
    use std::fs;
    use std::process::Command;

    fn init_git_repo(dir: &std::path::Path) -> std::io::Result<()> {
        fs::create_dir_all(dir)?;
        Command::new("git")
            .arg("-C")
            .arg(dir)
            .arg("init")
            .status()?;
        Command::new("git")
            .arg("-C")
            .arg(dir)
            .arg("config")
            .arg("user.email")
            .arg("test@example.com")
            .status()?;
        Command::new("git")
            .arg("-C")
            .arg(dir)
            .arg("config")
            .arg("user.name")
            .arg("Test User")
            .status()?;
        Ok(())
    }

    #[test]
    fn test_git_success() {
        let tmp = std::env::temp_dir().join(format!("git_test_{}", std::process::id()));
        init_git_repo(&tmp).expect("repo init");
        let file = tmp.join("README.md");
        fs::write(&file, "# hello").expect("write");
        Command::new("git")
            .arg("-C")
            .arg(&tmp)
            .arg("add")
            .arg("README.md")
            .status()
            .expect("git add");
        Command::new("git")
            .arg("-C")
            .arg(&tmp)
            .arg("commit")
            .arg("-m")
            .arg("initial")
            .status()
            .expect("git commit");
        let out = git(&tmp, &["rev-parse", "HEAD"]);
        assert!(out.is_some());
        let hash = out.unwrap();
        assert!(!hash.is_empty());
    }

    #[test]
    fn test_git_boundary_empty_args() {
        let tmp = std::env::temp_dir().join(format!("git_test_{}", std::process::id()));
        init_git_repo(&tmp).expect("repo init");
        let out = git(&tmp, &[]);
        assert!(out.is_none());
    }

    #[test]
    fn test_git_success_submodule_status() {
        let tmp = std::env::temp_dir().join(format!("git_test_{}", std::process::id()));
        init_git_repo(&tmp).expect("repo init");
        let out = git(&tmp, &["status", "--porcelain"]);
        assert!(out.is_some());
        let s = out.unwrap();
        assert_eq!(s.trim(), "");
    }

    #[test]
    fn test_git_error_nonexistent_dir() {
        let bad = std::env::temp_dir().join(format!("nonexistent_{}", std::process::id()));
        let out = git(&bad, &["status"]);
        assert!(out.is_none());
    }

    #[test]
    fn test_git_error_not_a_git_repo() {
        let tmp = std::env::temp_dir().join(format!("plain_dir_{}", std::process::id()));
        fs::create_dir_all(&tmp).expect("dir");
        let out = git(&tmp, &["status"]);
        assert!(out.is_none());
    }

    #[test]
    fn test_git_adversarial_args() {
        let tmp = std::env::temp_dir().join(format!("git_test_{}", std::process::id()));
        init_git_repo(&tmp).expect("repo init");
        // weird but valid git option
        let out = git(&tmp, &["-c", "core.quotePath=false", "status"]);
        assert!(out.is_some());
   
