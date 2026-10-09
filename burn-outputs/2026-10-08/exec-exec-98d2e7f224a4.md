# Burn execution exec-98d2e7f224a4

- ts: 2026-10-08T20:11:51Z
- lane: nvidia
- task_id: task-7916b7dcc405
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for unhex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3fab6e602d1d6cc1
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 10277
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-98d2e7f224a4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-98d2e7f224a4.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_unhex {
    use super::unhex;

    #[test]
    fn test_unhex_empty() {
        assert_eq!(unhex("").unwrap(), Vec::<u8>::new());
    }

    #[test]
    fn test_unhex_single_byte() {
        assert_eq!(unhex("00").unwrap(), vec![0]);
    }

    #[test]
    fn test_unhex_full_range() {
        // Build a string containing every possible byte value as two‑digit hex.
        let hex_str: String = (0u8..=255)
            .map(|b| format!("{:02x}", b))
            .collect();
        let bytes: Vec<u8> = (0u8..=255).collect();
        assert_eq!(unhex(&hex_str).unwrap(), bytes);
    }

    #[test]
    fn test_unhex_odd_length() {
        assert!(unhex("0").is_err());
    }

    #[test]
    fn test_unhex_invalid_character() {
        assert!(unhex("0g").is_err());
    }

    #[test]
    fn test_unhex_adversarial_long_input_with_trailing_garbage() {
        // Create a very long string that is almost all valid hex, then append a non‑hex.
        let mut s = String::with_capacity(10_000);
        s.push_str(&"0".repeat(9_999)); // 9 999 times '0' -> still even length so far
        s.push('g');                    // makes length odd and introduces invalid char
        assert!(unhex(&s).is_err());
    }
}
```
