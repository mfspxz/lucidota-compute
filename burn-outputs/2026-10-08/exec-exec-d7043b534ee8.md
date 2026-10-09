# Burn execution exec-d7043b534ee8

- ts: 2026-10-08T20:24:27Z
- lane: nvidia
- task_id: task-401826bfc7ca
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for canon_dir in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 776ea18cc17ecbae
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15447
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d7043b534ee8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d7043b534ee8.txt

## Output excerpt

#[cfg(test)]
mod tests_canon_dir {
    use super::canon_dir;
    use std::env;
    use std::path::PathBuf;

    #[test]
    fn test_default_when_unset() {
        env::remove_var("CANON_DIR");
        let path = canon_dir();
        assert_eq!(path, PathBuf::from("/home/hatch/workspace/canon"));
    }

    #[test]
    fn test_honors_env_var() {
        env::set_var("CANON_DIR", "/tmp/mycanon");
        let path = canon_dir();
        assert_eq!(path, PathBuf::from("/tmp/mycanon"));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_env_var_empty_string() {
        env::set_var("CANON_DIR", "");
        let path = canon_dir();
        assert_eq!(path, PathBuf::from(""));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_env_var_whitespace() {
        env::set_var("CANON_DIR", "   ");
        let path = canon_dir();
        assert_eq!(path, PathBuf::from("   "));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_env_var_relative_path() {
        env::set_var("CANON_DIR", "./relative");
        let path = canon_dir();
        assert_eq!(path, PathBuf::from("./relative"));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_adversarial_env_var_path_traversal() {
        env::set_var("CANON_DIR", "../../../etc/passwd");
        let path = canon_dir();
        assert_eq!(path, PathBuf::from("../../../etc/passwd"));
        env::remove_var("CANON_DIR");
    }
}
