# Burn execution exec-dcd5a40803d5

- ts: 2026-10-08T20:45:18Z
- lane: nvidia
- task_id: task-9a0aa55d6fdc
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for hex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5dfc4bb0ecec2f62
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 9240
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-dcd5a40803d5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-dcd5a40803d5.txt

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
    fn test_hex_full_byte_range() {
        let mut bytes = Vec::with_capacity(256);
        for i in 0u8..=255 {
            bytes.push(i);
        }
        let hexed = hex(&bytes);
        assert_eq!(hexed.len(), 512);
        for (i, chunk) in hexed.as_bytes().chunks(2).enumerate() {
            let expected = format!("{:02x}", i as u8);
            assert_eq!(std::str::from_utf8(chunk).unwrap(), expected);
        }
    }

    #[test]
    fn test_unhex_odd_length_error() {
        assert!(unhex("abc").is_err());
    }

    #[test]
    fn test_unhex_non_hex_error() {
        assert!(unhex("zz").is_err());
        assert!(unhex("0x").is_err());
        assert!(unhex("GH").is_err());
    }

    #[test]
    fn test_unhex_adversarial_input() {
        // Very long string with mixed valid/invalid hex; should not panic
        let long_invalid = "0".repeat(usize::MAX / 2) + "G";
        assert!(unhex(&long_invalid).is_err());

        // Unicode non-ASCII should be rejected
        assert!(unhex("💀").is_err());
        assert!(unhex("café").is_err());

        // Ensure hex -> unhex roundtrip works for valid data
        let original: Vec<u8> = (0..=255).collect();
        let encoded = hex(&original);
        let decoded = unhex(&encoded).expect("valid hex");
        assert_eq!(decoded, original);
    }
}
