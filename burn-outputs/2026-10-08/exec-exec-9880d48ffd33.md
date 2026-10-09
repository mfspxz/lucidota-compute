# Burn execution exec-9880d48ffd33

- ts: 2026-10-08T20:27:25Z
- lane: nvidia
- task_id: task-e33a829e7e53
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for git in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ec162e4439f2e59d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22546
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9880d48ffd33"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9880d48ffd33.txt

## Output excerpt

Reasoning: We need six tests for the `git` helper: three happy-path/boundary (head hash, status porcelain, showing toplevel), two error-path (non‑existent dir, invalid arg), and one adversarial (extremely long argument to ensure no panic). Use only std and crate items, set up temporary git repos via `std::process::Command::new("git")`. Use `tempdir` via `std::env::temp_dir()` and a unique name to avoid collisions. Each test asserts the expected `Option<String>` behavior.

Now the test module code:

```rust
#[cfg(test)]
mod tests_git {
    use super::*;
    use std::env;
    use std::fs;
    use std::path::{Path, PathBuf};
    use std::process::Command;

    /// Creates a bare Git repo with an initial commit at `dir`.
    fn init_git_repo(dir: &Path) {
        Command::new("git")
            .arg("init")
            .arg(dir)
            .status()
            .expect("git init");
        Command::new("git")
            .arg("-C")
            .arg(dir)
            .arg("config")
            .arg("user.email")
            .arg("test@example.com")
            .status()
            .expect("set user.email");
        Command::new("git")
            .arg("-C")
            .arg(dir)
            .arg("config")
            .arg("user.name")
            .arg("Test User")
            .status()
            .expect("set user.name");
        let readme = dir.join("README.md");
        fs::write(&readme, "# test").expect("write README");
        Command::new("git")
            .arg("-C")
            .arg(dir)
            .arg("add")
            .arg("README.md")
            .status()
            .expect("git add");
        Command::new("git")
            .arg("-C")
            .arg(dir)
            .arg("commit")
            .arg("-m")
            .arg("initial")
            .status()
            .expect("git commit");
    }

    #[test]
    fn test_git_head_hash() {
        let td = env::temp_dir().join(format!("test_git_head_{}", process::id()));
        fs::create_dir_all(&td).expect("create temp dir");
        init_git_repo(&td);
        let hash = git(&td, &["rev-parse", "HEAD"]).expect("git rev-parse HEAD");
        assert!(!hash.is_empty());
        assert_eq!(hash.len(), 40); // SHA‑1 length
    }

    #[test]
    fn test_git_status_porcelain() {
        let td = env::temp_dir().join(format!("test_git_status_{}", process::id()));
        fs::create_dir_all(&td).expect("create temp dir");
        init_git_repo(&td);
        let out = git(&td, &["status", "--porcelain"]).expect("git status");
        assert_eq!(out.trim(), ""); // clean repo
    }

    #[test]
    fn test_git_show_toplevel_returns_dir() {
        let td = env::temp_dir().join(format!("test_git_toplevel_{}", process::id()));
        fs::create_dir_all(&td).expect("create temp dir");
        init_git_repo(&td);
        let out = git(&td, &["rev-parse", "--show-toplevel"]).expect("show-toplevel");
        assert_eq!(out, td.to_string_lossy());
    }

    #[test]
    fn test_git_nonexistent_di
