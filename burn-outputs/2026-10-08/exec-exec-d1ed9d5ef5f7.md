# Burn execution exec-d1ed9d5ef5f7

- ts: 2026-10-08T20:35:36Z
- lane: nvidia
- task_id: task-522ac8e4ad7e
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for hex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 55a8c60cc8834417
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 9438
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d1ed9d5ef5f7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d1ed9d5ef5f7.txt

## Output excerpt

#[cfg(test)]
mod tests_hex {
    use super::{hex, unhex};

    #[test]
    fn test_hex_empty() {
        assert_eq!(hex(&[]), "");
    }

    #[test]
    fn test_hex_single_byte_zero() {
        assert_eq!(hex(&[0x00]), "00");
    }

    #[test]
    fn test_hex_multiple_bytes() {
        let data = [0xde, 0xad, 0xbe, 0xef, 0x00, 0xff];
        assert_eq!(hex(&data), "deadbeef00ff");
    }

    #[test]
    fn test_unhex_valid() {
        let s = "deadbeef00ff";
        let expected = vec![0xde, 0xad, 0xbe, 0xef, 0x00, 0xff];
        assert_eq!(unhex(s).unwrap(), expected);
    }

    #[test]
    fn test_unhex_error_odd_length() {
        assert!(unhex("deadbe").is_err());
    }

    #[test]
    fn test_adversarial_whitespace() {
        // hostile caller may inject spaces; unhex should reject
        assert!(unhex(" deadbeef").is_err());
        assert!(unhex("deadbeef ").is_err());
        assert!(unhex("de ad be ef").is_err());
    }
}
