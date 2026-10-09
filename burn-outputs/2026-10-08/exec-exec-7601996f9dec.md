# Burn execution exec-7601996f9dec

- ts: 2026-10-08T20:35:23Z
- lane: nvidia
- task_id: task-cc7afdf4ca19
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for source_id in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0d41d327a8feb2ef
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26065
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7601996f9dec"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7601996f9dec.txt

## Output excerpt

#[cfg(test)]
mod tests_source_id {
    use super::source_id;
    use std::panic;

    #[test]
    fn test_source_id_matches_definition() {
        let h = env!("GIT_HASH");
        let id = source_id();
        if h == "unknown-no-git-head" {
            assert_eq!(id, h);
        } else {
            let expected = format!("git:{}", &h[..12.min(h.len())]);
            assert_eq!(id, expected);
        }
    }

    #[test]
    fn test_source_id_length_bounds() {
        let id = source_id();
        let max_len = std::cmp::max("unknown-no-git-head".len(), 4 + 12);
        assert!(id.len() <= max_len);
    }

    #[test]
    fn test_source_id_no_newline_or_control() {
        let id = source_id();
        assert!(!id.contains('\n'));
        assert!(!id.contains('\r'));
        assert!(!id.bytes().any(|b| b < 0x20));
    }

    #[test]
    fn test_source_id_does_not_panic() {
        let result = panic::catch_unwind(|| source_id());
        assert!(result.is_ok());
    }

    #[test]
    fn test_source_id_utf8_valid() {
        let id = source_id();
        let _ = std::str::from_utf8(id.as_bytes()).expect("source_id must be valid UTF-8");
    }

    #[test]
    fn test_source_id_idempotent()
