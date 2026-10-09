# Burn execution exec-102da08f3c87

- ts: 2026-10-08T20:15:10Z
- lane: nvidia
- task_id: task-a22f6f22751f
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for hex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b23c0e459c0855e1
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17647
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-102da08f3c87"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-102da08f3c87.txt

## Output excerpt

#[cfg(test)]
mod tests_hex {
    use super::hex;

    #[test]
    fn test_hex_empty() {
        assert_eq!(hex(&[]), "");
    }

    #[test]
    fn test_hex_single_zero() {
        assert_eq!(hex(&[0]), "00");
    }

    #[test]
    fn test_hex_single_max() {
        assert_eq!(hex(&[255]), "ff");
    }

    #[test]
    fn test_hex_full_range() {
        let mut v = Vec::new();
        for i in 0u8..=255 {
            v.push(i);
        }
        let expected: String = (0u8..=255).map(|b| format!("{:02x}", b)).collect();
        assert_eq!(hex(&v), expected);
    }

    #[test]
    fn test_hex_roundtrip_with_unhex() {
        let data = b"hello world!";
        let hexed = hex(data);
        let unhexed = super::unhex(&hexed).expect("valid hex");
        assert_eq!(unhexed, data);
    }

    #[test]
    fn test_hex_adversarial_nonutf8_bytes() {
        // Bytes that are not valid UTF-8
        let data = [0xfe, 0xff, 0x80, 0x00];
        let hexed = hex(&data);
        // Ensure output is lower-case hex
        assert!(!hexed.chars().any(|c| c.is_ascii_uppercase()));
        // Round-trip must recover original bytes
        let recovered = super::unhex(&hexed).expect("should be valid hex");
        assert_eq!(&recovered, &data);
    }
}
