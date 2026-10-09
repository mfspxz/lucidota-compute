# Burn execution exec-25a52fe6431b

- ts: 2026-10-08T20:56:33Z
- lane: nvidia
- task_id: task-7ec81e7cdda2
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for git in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1ac9c9a6dcde903d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19694
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-25a52fe6431b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-25a52fe6431b.txt

## Output excerpt

#[cfg(test)]
mod tests_git {
    use super::*;
    use std::fs;
    use std::env;
    use std::path::Path;

    fn setup_repo<P: AsRef<Path>>(dir: P) {
        let _ = fs::remove_dir_all(dir.as_ref());
        fs::create_dir_all(dir.as_ref()).expect("create dir");
        let _ = Command::new("git")
            .arg("-C")
            .arg(dir.as_ref())
            .arg("init")
            .status()
            .expect("git init");
        let _ = Command::new("git")
            .arg("-C")
            .arg(dir.as_ref())
            .arg("config")
            .arg("user.name")
            .arg("test")
            .status();
        let _ = Command::new("git")
            .arg("-C")
            .arg(dir.as_ref())
            .arg("config")
            .arg("user.email")
            .arg("test@example.com")
            .status();
        let _ = Command::new("git")
            .arg("-C")
            .arg(dir.as_ref())
            .arg("commit")
            .arg("--allow-empty")
            .arg("-m")
            .arg("initial")
            .status();
    }

    #[test]
    fn test_git_happy_path_show_toplevel() {
        let tmp = env::temp_dir().join("git_test_toplevel");
        setup_repo(&tmp);
        let out = git(&tmp, &["rev-parse", "--show-toplevel"]);
        assert_eq!(out, Some(tmp.to_string_lossy().into_owned()));
    }

    #[test]
    fn test_git_happy_path_version() {
        let out = git(env::temp_dir().as_ref(), &["--version"]);
        assert!(out.is_some());
        let v = out.unwrap();
        assert!(v.starts_with("git version"));
    }

    #[test]
    fn test_git_happy_path_is_inside_work_tree() {
        let tmp = env::temp_dir().join("git_test_inside");
        setup_repo(&tmp);
        let inside = git(&tmp, &["rev-parse", "--is-inside-work-tree"]);
        assert_eq!(inside, Some("true".to_string()));
        let outside = git(env::temp_dir().as_ref(), &["rev-parse", "--is-inside-work-tree"]);
        assert_eq!(outside, Some("false".to_string()));
    }

    #[test]
    fn test_git_error_nonexistent_dir() {
        let nonexistent = env::temp_dir().join("does_not_exist_12345");
        let out = git(&nonexistent, &["status"]);
        assert_eq!(out, None);
    }

    #[test]
    fn test_git_error_invalid_cmd() {
        let tmp = env::temp_dir().join("git_test_invalid");
        fs::create_dir_all(&tmp).expect("create dir");
        let out = git(&tmp, &["this-command-does-not-exist"]);
        assert_eq!(out, None);
    }

    #[test]
    fn test_git_adversarial_weird_inputs() {
        // directory with odd characters
        let weird = env::temp_dir().join(r"weird\ dir/with\0"?);
        // Since we cannot have null in &str, use printable weirdness
        let weird = env::temp_dir().join("weird dir with spaces and 'quotes'");
        fs::create_dir_all(&weird).expect("create weird dir");
        // Should not panic; git -C works with quoted paths via OS
        let out = git(&weird, &["rev-parse", "--show-toplevel
