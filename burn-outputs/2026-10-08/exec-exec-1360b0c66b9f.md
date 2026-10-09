# Burn execution exec-1360b0c66b9f

- ts: 2026-10-08T21:05:03Z
- lane: nvidia
- task_id: task-5c5f13b68724
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for hex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9520721760299481
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18893
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1360b0c66b9f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1360b0c66b9f.txt

## Output excerpt

#[cfg(test)]
mod tests_hex {
    use super::hex;

    #[test]
    fn test_hex_empty() {
        assert_eq!(hex(&[]), "");
    }

    #[test]
    fn test_hex_single_byte() {
        assert_eq!(hex(&[0x00]), "00");
        assert_eq!(hex(&[0x0f]), "0f");
        assert_eq!(hex(&[0xf0]), "f0");
        assert_eq!(hex(&[0xff]), "ff");
    }

    #[test]
    fn test_hex_boundary_max_byte() {
        let data: Vec<u8> = (0u8..=255).collect();
        let expected: String = data.iter().map(|b| format!("{:02x}", b)).collect();
        assert_eq!(hex(&data), expected);
    }

    #[test]
    fn test_hex_output_contains_only_lowercase_hex_digits() {
        let data: Vec<u8> = (0..1_000).map(|i| (i * 123 + 7) as u8).collect();
        let out = hex(&data);
        assert!(out.chars().all(|c| c.is_ascii_hexdigit() && c.is_ascii_lowercase()));
    }

    #[test]
    fn test_hex_output_length_is_twice_input_len() {
        for &len in &[0usize, 1, 2, 13, 100, 1_024] {
            let data: Vec<u8> = (0..len as u8).collect();
            let out = hex(&data);
            assert_eq!(out.len(), len * 2, "length mismatch for input length {}", len);
        }
    }

    #[test]
    fn test_hex_adversarial_large_and_mutated_slice() {
        // Large input to stress allocation/loop limits
        let mut big: Vec<u8> = vec![0xaa; 10_000];
        // Mutate the vector while we hold an immutable slice to ensure we don't
        // rely on the vector not changing (the slice is taken before mutation).
        let slice = &big[..];
        big[0] = 0x55; // mutation after slice creation
        let out = hex(slice);
        // Expect the hash of the original slice (all 0xaa) because the slice
        // reflects the state at the time of borrowing.
        let expected = "aa".repeat(10_000);
        assert_eq!(out, expected);
    }
}
