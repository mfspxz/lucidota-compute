# Burn execution exec-e3dbec5db682

- ts: 2026-10-08T20:58:26Z
- lane: nvidia
- task_id: task-92d4fcb09828
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for unhex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ac1c903da705ab96
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15923
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e3dbec5db682"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e3dbec5db682.txt

## Output excerpt

#[cfg(test)]
mod tests_unhex {
    use super::unhex;

    #[test]
    fn test_empty_string() {
        assert_eq!(unhex(""), Ok(vec![]));
    }

    #[test]
    fn test_single_byte() {
        assert_eq!(unhex("00"), Ok(vec![0]));
        assert_eq!(unhex("FF"), Ok(vec![255]));
        assert_eq!(unhex("aB"), Ok(vec![0xAB]));
    }

    #[test]
    fn test_boundary_even_length() {
        let s = "00".repeat(128); // 256 chars
        let expected = vec![0u8; 128];
        assert_eq!(unhex(&s).unwrap(), expected);
    }

    #[test]
    fn test_odd_length_error() {
        assert!(unhex("0").is_err());
        assert!(unhex("000").is_err());
    }

    #[test]
    fn test_non_hex_character_error() {
        assert!(unhex("0G").is_err());
        assert!(unhex("0g").is_err());
        assert!(unhex("0 ").is_err());
        assert!(unhex("0\n").is_err());
    }

    #[test]
    fn test_adversarial_unicode_input() {
        // Non‑ASCII Unicode that is not a hex digit; should error, not panic.
        let bad = "\u{FFFE}00";
        assert!(unhex(bad).is_err());
        // Very long string with an invalid trailing character.
        let long_bad = "0".repeat(10_000) + "G";
        assert!(unhex(&long_bad).is_err());
    }
}
