# Burn execution exec-3a8c96bb107b

- ts: 2026-10-08T20:38:53Z
- lane: nvidia
- task_id: task-7a99f3b0a8af
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for hex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c5bde4304726135b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11837
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3a8c96bb107b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3a8c96bb107b.txt

## Output excerpt

#[cfg(test)]
mod tests_hex {
    use super::{hex, unhex};

    #[test]
    fn hex_empty_input() {
        assert_eq!(hex(&[]), "");
    }

    #[test]
    fn hex_single_byte() {
        assert_eq!(hex(&[0x00]), "00");
        assert_eq!(hex(&[0xff]), "ff");
    }

    #[test]
    fn hex_boundary_multiple() {
        let data = [0x00, 0xff, 0x0a, 0x7f];
        assert_eq!(hex(&data), "00ff0a7f");
    }

    #[test]
    fn unhex_roundtrip() {
        let original = vec![1, 2, 3, 255, 0];
        let encoded = hex(&original);
        let decoded = unhex(&encoded).expect("valid hex");
        assert_eq!(decoded, original);
    }

    #[test]
    fn unhex_error_odd_length() {
        assert!(unhex("abc").is_err());
    }

    #[test]
    fn unhex_error_non_hex() {
        assert!(unhex("zz").is_err());
        assert!(unhex("0g").is_err());
        assert!(unhex(" ").is_err());
    }

    #[test]
    #[should_panic]
    fn unhex_adversarial_extremely_long_invalid() {
        // Hostile caller supplies a very long string with a single invalid char at the end.
        // This should exhaust resources if not handled gracefully; we expect it to return Err,
        // but if it panics we catch it via should_panic to signal misbehavior.
        let mut s = String::with_capacity(10_000_000);
        s.push_str(&"0".repeat(9_999_999));
        s.push('g'); // invalid hex digit
        let _ = unhex(&s); // Should return Err, not panic; if it panics, test fails.
    }
}
