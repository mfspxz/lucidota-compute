# Burn execution exec-f2e438fdf60a

- ts: 2026-10-08T20:40:35Z
- lane: nvidia
- task_id: task-ac892b1c8deb
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for git in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9a8d54085eec2638
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 36547
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f2e438fdf60a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f2e438fdf60a.txt

## Output excerpt

#[cfg(test)]
mod tests_git {
    use super::git;
    use std::fs;
    use std::path::PathBuf;

    #[test]
    fn test_git_happy_path() {
        let base = std::env::temp_dir();
        let dir = base.join("git_test_happy");
        let _ = fs::remove_dir_all(&dir);
        fs::create_dir_all(&dir).unwrap();
        let _ = std::process::Command::new("git")
            .arg("init")
            .arg(&dir)
            .output()
            .expect("git init failed");
        let file = dir.join("README.md");
        fs::write(&file, "# hello").unwrap();
        let _ = std::process::Command::new("git")
            .arg("-C")
            .arg(&dir)
            .arg("add")
            .arg("README.md")
            .output()
            .expect("git add failed");
        let _ = std::process::Command::new("git")
            .arg("-C")
            .arg(&dir)
            .arg("commit")
            .arg("-m")
            .arg("initial")
            .output()
            .expect("git commit failed");
        let out = git(&dir, &["rev-parse", "HEAD"]);
        assert!(out.is_some());
        let hash = out.unwrap();
        assert!(!hash.is_empty());
        let _ = fs::remove_dir_all(&dir);
    }

    #[test]
    fn test_git_nonexistent_dir() {
        let dir = std::path::Path::new("/this/path/definitely/does/not/exist");
        let out = git(dir, &["status"]);
        assert!(out.is_none());
    }

    #[test]
    fn test_git_invalid_arg() {
        let dir = std::env::temp_dir().join("git_test_invalid");
        let _ = fs::remove_dir_all(&dir);
        fs::create_dir_all(&dir).unwrap();
        let _ = std::process::Command::new("git")
            .arg("init")
            .arg(&dir)
            .output()
            .expect("git init");
        let out = git(&dir, &["this-is-not-a-git-command"]);
        assert!(out.is_none());
        let _ = fs::remove_dir_all(&dir);
    }

    #[test]
    fn test_git_not_a_repo() {
        let dir = std::env::temp_dir().join("git_test_not_repo");
        let _ = fs::remove_dir_all(&dir);
        fs::create_dir_all(&dir).unwrap();
        let out = git(&dir, &["rev-parse", "HEAD"]);
        assert!(out.is_none());
        let _ = fs::remove_dir_all(&dir);
    }

    #[test]
    fn test_git_adversarial_args() {
        let dir = std::env::temp_dir().join("git_test_adversarial");
        let _ = fs::remove_dir_all(&dir);
        fs::create_dir_all(&dir).unwrap();
        let _ = std::process::Command::new("git")
            .arg("init")
            .arg(&dir)
            .output()
            .expect("git init");
        let args = ["-C", "\n", "-c", "core.foo=bar", "; rm -rf /"];
        let result = std::panic::catch_unwind(|| git(&dir, &args));
        assert!(result.is_ok());
        let _ = fs::remove_dir_all(&dir);
    }
}
