# Burn execution exec-7e3550c94ee4

- ts: 2026-10-08T20:48:34Z
- lane: nvidia
- task_id: task-5820683b0b45
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for hex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1b4fef3fc503ce18
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11565
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7e3550c94ee4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7e3550c94ee4.txt

## Output excerpt

#[cfg(test)]
mod tests_hex {
    use super::{hex, unhex};

    #[test]
    fn test_hex_empty() {
        assert_eq!(hex(&[]), "");
    }

    #[test]
    fn test_hex_single_byte() {
        assert_eq!(hex(&[0x00]), "00");
        assert_eq!(hex(&[0xFF]), "ff");
    }

    #[test]
    fn test_hex_roundtrip() {
        let data = vec![0x01, 0x23, 0x45, 0x67, 0x89, 0xAB, 0xCD, 0xEF];
        let encoded = hex(&data);
        let decoded = unhex(&encoded).expect("valid hex");
        assert_eq!(decoded, data);
    }

    #[test]
    fn test_unhex_odd_length() {
        assert!(unhex("abc").is_err());
    }

    #[test]
    fn test_unhex_invalid_char() {
        assert!(unhex("zz").is_err());
        assert!(unhex("0g").is_err());
    }

    #[test]
    fn test_adversarial_whitespace_and_newline() {
        // whitespace should be rejected
        assert!(unhex(" 00").is_err());
        assert!(unhex("00 ").is_err());
        assert!(unhex("0\n0").is_err());
        // extremely long valid hex should not panic
        let long = "00".repeat(1_000_000);
        let decoded = unhex(&long).expect("should succeed");
        assert_eq!(decoded.len(), 1_000_000);
        // all bytes zero
        assert!(decoded.iter().all(|&b| b == 0));
    }
}
