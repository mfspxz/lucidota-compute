# Burn execution exec-9e12a337c972

- ts: 2026-10-08T20:42:16Z
- lane: nvidia
- task_id: task-2491573aa02f
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for hex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 92479ae415985bce
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21368
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9e12a337c972"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9e12a337c972.txt

## Output excerpt

#[cfg(test)]
mod tests_hex {
    use super::{hex, unhex};

    #[test]
    fn test_hex_empty() {
        assert_eq!(hex(&[]), "");
    }

    #[test]
    fn test_hex_single_byte_varied() {
        assert_eq!(hex(&[0x00]), "00");
        assert_eq!(hex(&[0x0a]), "0a");
        assert_eq!(hex(&[0xff]), "ff");
    }

    #[test]
    fn test_hex_full_range() {
        let data: Vec<u8> = (0u8..=255).collect();
        let expected: String = data.iter().map(|b| format!("{:02x}", b)).collect();
        assert_eq!(hex(&data), expected);
    }

    #[test]
    fn test_unhex_invalid_length() {
        assert!(unhex("abc").is_err());
    }

    #[test]
    fn test_unhex_invalid_char() {
        assert!(unhex("zz").is_err());
    }

    #[test]
    fn test_hex_large_input_adversarial() {
        let size = 1_000_000usize;
        let data = vec![0xABu8; size];
        let encoded = hex(&data);
        assert_eq!(encoded.len(), size * 2);
        for chunk in encoded.as_bytes().chunks(2) {
            assert_eq!(chunk, b"ab");
        }
    }
}
