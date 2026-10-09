# Burn execution exec-560781e5d05c

- ts: 2026-10-08T20:35:40Z
- lane: nvidia
- task_id: task-f77d68ba4c74
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for unhex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: baa6348fa48d9f18
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11287
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-560781e5d05c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-560781e5d05c.txt

## Output excerpt

#[cfg(test)]
mod tests_unhex {
    use super::*;

    #[test]
    fn test_unhex_empty() {
        assert_eq!(unhex("").unwrap(), Vec::<u8>::new());
    }

    #[test]
    fn test_unhex_single_byte() {
        assert_eq!(unhex("00").unwrap(), vec![0]);
        assert_eq!(unhex("ff").unwrap(), vec![255]);
        assert_eq!(unhex("Ab").unwrap(), vec![0xAb]);
    }

    #[test]
    fn test_unhex_large_even_input() {
        let hex = "ff".repeat(256); // 512 chars -> 256 bytes of 0xFF
        let bytes = unhex(&hex).expect("valid hex");
        assert_eq!(bytes.len(), 256);
        assert!(bytes.iter().all(|&b| b == 0xFF));
    }

    #[test]
    fn test_unhex_odd_length_error() {
        assert!(unhex("0").is_err());
        assert!(unhex("000").is_err());
        assert!(unhex("deadbe").is_err()); // length 5
    }

    #[test]
    fn test_unhex_invalid_hex_char_error() {
        assert!(unhex("0g").is_err()); // g not hex
        assert!(unhex("FF!").is_err()); // ! not hex
        assert!(unhex(" 00").is_err()); // space not hex
        assert!(unhex("00\n").is_err()); // newline not hex
    }

    #[test]
    fn test_unhex_adversarial_mixed_case_and_whitespace() {
        // Mixed case is fine, but any non‑hex should error
        assert!(unhex("0aBcDeF").is_ok()); // valid mixed case
        assert!(unhex("0aBcDeF ").is_err()); // trailing space
        assert!(unhex(" 0aBcDeF").is_err()); // leading space
        assert!(unhex("0aBcDeF\u{0000}").is_err()); // null byte in UTF‑8 string (invalid)
    }
}
