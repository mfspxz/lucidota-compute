# Burn execution exec-6be2e77539a8

- ts: 2026-10-08T20:25:57Z
- lane: nvidia
- task_id: task-7c7eb7a0a0fa
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for hex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ffacb8ceabe90d32
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11209
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6be2e77539a8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6be2e77539a8.txt

## Output excerpt

#[cfg(test)]
mod tests_hex {
    use super::*;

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
    fn test_hex_boundary_max() {
        let data: Vec<u8> = (0..255).collect();
        let expected: String = data.iter().map(|b| format!("{:02x}", b)).collect();
        assert_eq!(hex(&data), expected);
    }

    #[test]
    fn test_unhex_valid() {
        assert_eq!(unhex("00ff").ok(), Some(vec![0x00, 0xff]));
        assert_eq!(unhex("abCD").ok(), Some(vec![0xab, 0xcd]));
    }

    #[test]
    fn test_unhex_error_odd_length() {
        assert!(unhex("0af").is_err());
    }

    #[test]
    fn test_unhex_error_non_hex() {
        assert!(unhex("0xgg").is_err());
    }

    #[test]
    fn test_adversarial_malformed_with_null_bytes() {
        assert!(unhex("00 ff").is_err());
        assert!(unhex("00\nff").is_err());
        let out = hex(&[0, 255]);
        assert!(!out.contains(' '));
        assert!(!out.contains('\n'));
    }
}
