# Burn execution exec-82aca54bdc2a

- ts: 2026-10-08T21:03:10Z
- lane: nvidia
- task_id: task-b87713a832b6
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for git in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a837c9a62198a2bb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27242
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-82aca54bdc2a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-82aca54bdc2a.txt

## Output excerpt

#[cfg(test)]
mod tests_git {
    use super::*;
    use std::env;
    use std::fs;
    use std::path::{Path, PathBuf};
    use std::process::Command;

    fn test_repo() -> PathBuf {
        let base = env::temp_dir();
        let id = env::var("TEST_SEED")
            .unwrap_or_else(|_| std::process::id().to_string());
        let now = std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .unwrap()
            .as_nanos();
        let dir = base.join(format!("test_git_{}_{}", id, now));
        fs::create_dir_all(&dir).expect("create test dir");
        // init git repo
        Command::new("git")
            .arg("init")
            .arg(&dir)
            .status()
            .expect("failed to init git repo");
        // add a file and make a commit so HEAD exists
        let readme = dir.join("README.md");
        fs::write(&readme, "test").expect("write readme");
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .arg("add")
            .arg("README.md")
            .status()
            .expect("git add failed");
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .arg("commit")
            .arg("-m")
            .arg("initial commit")
            .status()
            .expect("git commit failed");
        dir
    }

    #[test]
    fn git_happy_path_basic() {
        let dir = test_repo();
        let out = git(&dir, &["rev-parse", "--show-toplevel"]);
        assert_eq!(out, Some(dir.to_string_lossy().into_owned()));
    }

    #[test]
    fn git_happy_path_with_args() {
        let dir = test_repo();
        let out = git(&dir, &["rev-parse", "HEAD"]);
        assert!(out.is_some());
        let hash = out.unwrap();
        // hash should be 40 hex chars
        assert_eq!(hash.len(), 40);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn git_happy_path_boundary_empty_args() {
        let dir = test_repo();
        // git with no arguments prints usage to stderr and exits non‑zero -> None
        assert_eq!(git(&dir, &[]), None);
    }

    #[test]
    fn git_error_path_nonexistent_dir() {
        let nonexistent = Path::new("/this/path/does/not/exist/12345");
        assert_eq!(git(nonexistent, &["status"]), None);
    }

    #[
