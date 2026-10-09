# Burn execution exec-f38c8d10d4a1

- ts: 2026-10-08T21:06:30Z
- lane: nvidia
- task_id: task-129e2c1e53d8
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for git in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4a4380d3ec9ae3c8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28181
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f38c8d10d4a1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f38c8d10d4a1.txt

## Output excerpt

#[cfg(test)]
mod tests_git {
    use super::git;
    use std::env;
    use std::fs;
    use std::io::Write;
    use std::path::Path;

    fn init_git_repo(dir: &Path) -> Result<(), std::io::Error> {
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

    fn commit_file(dir: &Path, name: &str, content: &str) -> Result<(), std::io::Error> {
        let mut file = fs::File::create(dir.join(name))?;
        file.write_all(content.as_bytes())?;
        Command::new("git")
            .arg("-C")
            .arg(dir)
            .arg("add")
            .arg(name)
            .status()?;
        Command::new("git")
            .arg("-C")
            .arg(dir)
            .arg("commit")
            .arg("-m")
            .arg("add file")
            .status()?;
        Ok(())
    }

    #[test]
    fn test_git_version() {
        let out = git(Path::new("."), &["--version"]);
        assert!(out.is_some());
        let v = out.unwrap();
        assert!(v.starts_with("git version"));
    }

    #[test]
    fn test_git_rev_parse_head() {
        let tmp = env::temp_dir().join("git_test_rev_parse");
        let _ = fs::remove_dir_all(&tmp);
        init_git_repo(&tmp).expect("repo init");
        commit_file(&tmp, "README.md", "# hello").expect("first commit");
        let hash = git(&tmp, &["rev-parse", "HEAD"]);
        assert!(hash.is_some());
        let h = hash.unwrap();
        assert!(!h.is_empty());
        assert_eq!(h.len(), 40); // SHA-1 length
    }

    #[test]
    fn test_git_ls_files_empty() {
        let tmp = env::temp_dir().join("git_test_ls_empty");
        let _ = fs::remove_dir_all(&tmp);
        init_git_repo(&tmp).expect("repo init");
        let out = git(&tmp, &["ls-files"]);
        assert!(out.is_some());
        assert_eq!(out.unwrap().trim(), "");
    }

    #[test]
    fn test_git_invalid_option() {
        let out = git(Path::new("."), &["--this-option-definitely-does-not-exist"]);
        assert!(out.is_none());
    }

    #[test]
    fn test_git_nonexistent_dir() {
        let nonexistent = env::temp_dir().join("this_path_should_not_exist_12345");
        let out = git(&nonexistent, &["status"]);
        assert!(out.is_none());
    }

    #[test]
    fn test_git_hostile_args_large() {
        // Create a huge args vector; ensure function does not panic.
        let huge: Vec<&str> = (0..10_000).map(|i| i.to_string().as_str()).collect();
        let out = git(Path::new("."), &huge);
        // Expect None because git will fail with 
