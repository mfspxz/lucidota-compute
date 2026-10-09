# Burn execution exec-de5476621ea8

- ts: 2026-10-08T20:48:14Z
- lane: nvidia
- task_id: task-cf5a1a520f00
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for source_id in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8a29bc98682fbb05
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20518
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-de5476621ea8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-de5476621ea8.txt

## Output excerpt

#[cfg(test)]
mod tests_source_id {
    use super::source_id;

    #[test]
    fn returns_expected_value() {
        const H: &str = env!("GIT_HASH");
        let expected = if H == "unknown-no-git-head" {
            H.to_string()
        } else {
            format!("git:{}", &H[..12.min(H.len())])
        };
        assert_eq!(source_id(), expected);
    }

    #[test]
    fn returns_git_prefix_when_not_unknown() {
        let id = source_id();
        const H: &str = env!("GIT_HASH");
        if H != "unknown-no-git-head" {
            assert!(id.starts_with("git:"));
            let suffix = &id[4..];
            assert!(suffix.len() <= 12);
            assert_eq!(suffix, &H[..12.min(H.len())]);
        }
    }

    #[test]
    fn suffix_length_boundary() {
        let id = source_id();
        const H: &str = env!("GIT_HASH");
        if H != "unknown-no-git-head" {
            let suffix = &id[4..];
            assert!(suffix.len() <= 12);
            if H.len() >= 12 {
                assert_eq!(suffix.len(), 12);
            } else {
                assert_eq!(suffix.len(), H.len());
            }
        }
    }

    #[test]
    fn never_panics() {
        for _ in 0..10_000 {
            let _ = source_id();
        }
    }

    #[test]
    fn always_returns_non_empty_string() {
        let id = source_id();
        assert!(!id.is_empty());
        // Additionally ensure it's valid UTF-8 (String guarantees this)
        let _ = std::str::from_utf8(id.as_bytes());
    }

    #[test]
    fn adversarial_long_hash() {
        // Mimic the logic with an attacker‑controlled long string.
        fn source_id_for(hash: &str) -> String {
            if hash == "unknown-no-git-head" {
                hash.to_string()
            } else {
                format!("git:{}", &hash[..12.min(hash.len())])
            }
        }
        let long = "🦀".repeat(5_000); //
