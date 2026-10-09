# Burn execution exec-763eb57088a6

- ts: 2026-10-08T20:33:51Z
- lane: nvidia
- task_id: task-c5b15f7b01ba
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for git in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 415b5ac1bf3175a6
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21631
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-763eb57088a6"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-763eb57088a6.txt

## Output excerpt

#[cfg(test)]
mod tests_git {
    use super::*;
    use std::env;
    use std::fs;
    use std::process::Command;

    fn init_git_repo(dir: &std::path::Path) {
        fs::create_dir_all(dir).unwrap();
        Command::new("git")
            .arg("-C")
            .arg(dir)
            .arg("init")
            .status()
            .unwrap();
        Command::new("git")
            .arg("-C")
            .arg(dir)
            .arg("config")
            .arg("user.email")
            .arg("test@example.com")
            .status()
            .unwrap();
        Command::new("git")
            .arg("-C")
            .arg(dir)
            .arg("config")
            .arg("user.name")
            .arg("Test User")
            .status()
            .unwrap();
        fs::write(dir.join("README.md"), "# test").unwrap();
        Command::new("git")
            .arg("-C")
            .arg(dir)
            .arg("add")
            .arg("README.md")
            .status()
            .unwrap();
        Command::new("git")
            .arg("-C")
            .arg(dir)
            .arg("commit")
            .arg("-m")
            .arg("initial commit")
            .status()
            .unwrap();
    }

    #[test]
    fn git_head_hash_works() {
        let dir = env::temp_dir().join(format!("test_git_{}", std::process::id()));
        init_git_repo(&dir);
        let out = git(&dir, &["rev-parse", "HEAD"]);
        assert!(out.is_some());
        let hash = out.unwrap();
        assert!(!hash.is_empty());
        assert_eq!(hash.len(), 40);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn git_show_toplevel_returns_dir() {
        let dir = env::temp_dir().
