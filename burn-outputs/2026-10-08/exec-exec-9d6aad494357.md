# Burn execution exec-9d6aad494357

- ts: 2026-10-08T20:22:55Z
- lane: nvidia
- task_id: task-1180528da980
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for hex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7be361e0e8f525a8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22448
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9d6aad494357"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9d6aad494357.txt

## Output excerpt

#[cfg(test)]
mod tests_hex {
    use super::hex;

    #[test]
    fn hex_empty() {
        assert_eq!(hex(&[]), "");
    }

    #[test]
    fn hex_single_zero() {
        assert_eq!(hex(&[0x00]), "00");
    }

    #[test]
    fn hex_mixed() {
        let data = [0xFF, 0x0A, 0x1B];
        assert_eq!(hex(&data), "ff0a1b");
    }

    #[test]
    fn hex_length_matches() {
        let data: Vec<u8> = (0..=255).collect();
        let s = hex(&data);
        assert_eq!(s.len(), data.len() * 2);
    }

    #[test]
    fn hex_only_hex_digits() {
        let data: Vec<u8> = (0..=255).collect();
        let s = hex(&data);
        assert!(s.chars().all(|c| c.is_ascii_hexdigit() && c.is_lowercase()));
    }

    #[test]
    fn hex_adversarial_hostile() {
        let hostile: Vec<u8> = vec![0xFF, 0xFE, 0xFD, 0x00, 0x01];
        let s = hex(&hostile);
        assert_eq!(s.len(), hostile.len() * 2);
        assert!(s.chars().all(|c| c.is_ascii_hexdigit()));
    }
}
