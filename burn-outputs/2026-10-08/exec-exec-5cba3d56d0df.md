# Burn execution exec-5cba3d56d0df

- ts: 2026-10-08T20:43:34Z
- lane: nvidia
- task_id: task-5cced18c0d3c
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for git in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 85c40f6dd253abae
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22757
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5cba3d56d0df"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5cba3d56d0df.txt

## Output excerpt

#[cfg(test)]
mod tests_git {
    use super::*;
    use std::env;
    use std::fs;
    use std::path::PathBuf;
    use std::process;

    fn init_git_repo(dir: &PathBuf) {
        let _ = fs::create_dir_all(dir);
        let _ = process::Command::new("git")
            .arg("init")
            .arg(dir)
            .output();
        let _ = process::Command::new("git")
            .arg("-C")
            .arg(dir)
            .arg("config")
            .arg("user.email")
            .arg("test@example.com")
            .output();
        let _ = process::Command::new("git")
            .arg("-C")
            .arg(dir)
            .arg("config")
            .arg("user.name")
            .arg("Test User")
            .output();
        let _ = process::Command::new("git")
            .arg("-C")
            .arg(dir)
            .arg("commit")
            .arg("--allow-empty")
            .arg("-m")
            .arg("initial")
            .output();
    }

    #[test]
    fn git_happy_path_basic() {
        let td = env::temp_dir();
        let repo = td.join(format!("test_git_{}", process::id()));
        init_git_repo(&repo);
        let hash = git(&repo, &["rev-parse", "HEAD"]).expect("git command succeeded");
        assert!(!hash.is_empty());
    }

    #[test]
    fn git_boundary_empty_args() {
        let td = env::temp_dir();
        let repo = td.join(format!("test_git_empty_{}", process::id()));
        init_git_repo(&repo);
        let out = git(&repo, &["rev-parse", "--show-toplevel"]).expect("success");
        assert_eq!(out, repo.to_string_lossy());
    }

    #[test]
    fn fn git_happy_path_subdir() {
        let td = env::temp_dir();
        let repo = td.join(format!("test_git_sub_{}", process::id()));
        init_git_repo(&repo);
        let sub = repo.join("sub");
        fs::create_dir_all(&sub).unwrap();
        let hash = git(&sub, &["rev-parse", "HEAD"]).expect("success");
        assert!(!hash.is_empty());
    }

    #[test]
    fn git_error_path_nonexistent_dir() {
        let nonexistent = env::temp_dir().join("does_not_exist_12345");
        let res = git(&nonexistent, &["rev-parse", "HEAD"]);
        assert_eq!(res, None);
    }

    #[test]
    fn git_error_path_invalid_command() {
        let td = env::temp_dir();
        let repo = td.join(format!("test_git_invalid_{}", process::id()));
        init_git_repo(&repo);
        let res = git(&repo, &["this-is-not-a-git-command"]);
        assert_eq!(res, None);
    }

    #[test]
    fn git_adversarial_malformed_args() {
        let td = env::temp_dir();
        let repo = td.join(format!("test_git_adv_{}", process::id()));
        init_git_repo(&repo);
        let res = git(&repo, &["rev-parse", "HEAD\n"]);
        assert_eq!(res, None);
        let long = "a".repeat(10_000);
        let res2 = git(&repo, &[long.as_str()]);
        assert_eq!(res2, None);
    }
}
