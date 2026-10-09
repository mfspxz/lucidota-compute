# Burn execution exec-50df347c014f

- ts: 2026-10-08T20:51:53Z
- lane: nvidia
- task_id: task-35e3d4c9da58
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for hex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2db05db05a0a05ca
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16570
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-50df347c014f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-50df347c014f.txt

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
        assert_eq!(hex(&[0xff]), "ff");
        assert_eq!(hex(&[0x0a]), "0a");
    }

    #[test]
    fn test_hex_length_and_charset() {
        let data: Vec<u8> = (0..=255).collect();
        let encoded = hex(&data);
        assert_eq!(encoded.len(), data.len() * 2);
        assert!(encoded.chars().all(|c| c.is_ascii_hexdigit()));
        assert!(encoded.chars().all(|c| c.is_ascii_lowercase()));
    }

    #[test]
    fn test_hex_roundtrip_with_unhex() {
        let data: Vec<u8> = (0..100).map(|i| (i.wrapping_mul(13)) as u8).collect();
        let encoded = hex(&data);
        let decoded = unhex(&encoded).expect("valid hex");
        assert_eq!(decoded, data);
    }

    #[test]
    fn test_hex_deterministic() {
        let data: Vec<u8> = vec![1, 2, 3, 255, 0];
        let first = hex(&data);
        let second = hex(&data);
        assert_eq!(first, second);
    }

    #[test]
    fn test_hex_adversarial_lowercase_only() {
        // Ensure no uppercase letters appear, even for bytes that would produce uppercase if format used uppercase.
        for b in 0u8..=255 {
            let s = hex(&[b]);
            assert!(s.chars().all(|c| c.is_ascii_lowercase() || c.is_ascii_digit()));
        }
    }
}
