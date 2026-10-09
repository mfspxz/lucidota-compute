# Burn execution exec-815aa5f19c33

- ts: 2026-10-08T20:13:23Z
- lane: nvidia
- task_id: task-3d6d0cf90417
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for git in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 204f57ff8cb958a2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27004
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-815aa5f19c33"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-815aa5f19c33.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_git {
    use super::git;
    use std::env;
    use std::fs;
    use std::process::Command;

    fn init_git_repo(dir: &fs::Path) {
        // initialize repo
        Command::new("git")
            .arg("init")
            .arg(dir)
            .status()
            .expect("failed to init git repo");
        // configure user (required for commit)
        Command::new("git")
            .arg("-C")
            .arg(dir)
            .arg("config")
            .arg("user.email")
            .arg("test@example.com")
            .status()
            .expect("failed to set git user.email");
        Command::new("git")
            .arg("-C")
            .arg(dir)
            .arg("config")
            .arg("user.name")
            .arg("Test User")
            .status()
            .expect("failed to set git user.name");
        // add a file and commit
        let file = dir.join("placeholder.txt");
        fs::write(&file, b"initial").expect("failed to write file");
        Command::new("git")
            .arg("-C")
            .arg(dir)
            .arg("add")
            .arg("placeholder.txt")
            .status()
            .expect("failed to git add");
        Command::new("git")
            .arg("-C")
            .arg(dir)
            .arg("commit")
            .arg("-m")
            .arg("initial commit")
            .status()
            .expect("failed to git commit");
    }

    #[test]
    fn happy_path_basic_rev_parse_head() {
        let temp_dir = env::temp_dir().join(format!("git_test_{}", std::process::id()));
        fs::create_dir_all(&temp_dir).expect("create temp dir");
        init_git_repo(&temp_dir);
        let out = git(&temp_dir, &["rev-parse", "HEAD"]);
        assert!(out.is_some());
        let hash = out.unwrap();
        assert!(!hash.is_empty());
        // basic sanity: hex string of length 40
        assert_eq!(hash.len(), 40);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn happy_path_show_toplevel() {
        let temp_dir = env::temp_dir().join(format!("git_test_{}", std::process::id()));
        fs::create_dir_all(&temp_dir).expect("create temp dir");
        init_git_repo(&temp_dir);
        let out = git(&temp_dir, &["rev-parse", "--show-toplevel"]);
        assert_eq!(out, Some(temp_dir.to_string_lossy().to_string()));
    }

    #[test]
    fn happy_path_empty_output_ls_files() {
        let temp_dir = env::temp_dir().join(format!("git_test_{}", std::process::id()));
        fs::create_dir_all(&temp_dir).expect("create temp dir");
        init_git_repo(&temp_dir);
        // No tracked files besides placeholder.txt which is staged/committed,
        // but ls-files without flags shows staged files; to get empty output we
        // ask for untracked files only.
        let out = git(&temp_dir, &["ls-files", "--others", "--exclude-standard"]);
        assert_eq!(out, Some("".to_string()));
    }

    #[test]
    fn error_path_nonexistent
