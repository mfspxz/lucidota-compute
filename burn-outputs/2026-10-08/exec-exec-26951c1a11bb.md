# Burn execution exec-26951c1a11bb

- ts: 2026-10-08T21:01:42Z
- lane: nvidia
- task_id: task-896dd370ceb2
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for hex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: fd4d5e153eec3417
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17105
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-26951c1a11bb"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-26951c1a11bb.txt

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
        let bytes = [255u8; 16];
        let expected = (0..16).map(|_| "ff").collect::<String>();
        assert_eq!(hex(&bytes), expected);
    }

    #[test]
    fn test_unhex_odd_length() {
        assert!(unhex("abc").is_err());
    }

    #[test]
    fn test_unhex_invalid_char() {
        assert!(unhex("gg").is_err());
    }

    #[test]
    fn test_unhex_adversarial() {
        // hex produces lower-case output regardless of input byte values
        let input = b"ABCDEF";
        let h = hex(input);
        assert_eq!(h, "414243444546");
        // unhex accepts both upper- and lower-case hex digits
        assert_eq!(unhex("414243444546").unwrap(), input);
        assert_eq!(unhex("414243444546".to_ascii_lowercase()).unwrap(), input);
        // rejects non-hex prefixes like "0x"
        assert!(unhex("0x4142").is_err());
        // rejects embedded spaces
        assert!(unhex("41 42").is_err());
    }
}
