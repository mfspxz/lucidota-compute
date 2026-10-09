# Burn execution exec-2ef5aed1ec54

- ts: 2026-10-08T20:32:30Z
- lane: nvidia
- task_id: task-b33828569355
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for hex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a70d375beced5b05
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17774
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2ef5aed1ec54"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2ef5aed1ec54.txt

## Output excerpt

**Reasoning (under 300 tokens):**  
We need six tests for the `hex` (and related `unhex`) functions in `envelope.rs`. Three happy‑path/boundary cases: empty input, single byte, and a larger buffer (256 bytes). Two error‑path cases for `unhex`: odd‑length string and non‑hex characters. One adversarial case: a string that looks valid but contains hidden Unicode or whitespace that should be rejected, ensuring the validation is strict. All tests use only `std` and crate items, calling `hex` and `unhex` directly.

```rust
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
        assert_eq!(hex(&[0xAB]), "ab");
    }

    #[test]
    fn test_hex_larger_buffer() {
        let mut data = Vec::with_capacity(256);
        for i in 0..256 {
            data.push(i as u8);
        }
        let expected: String = (0..256)
            .map(|i| format!("{:02x}", i as u8))
            .collect();
        assert_eq!(hex(&data), expected);
    }

    #[test]
    fn test_unhex_valid() {
        let s = "deadbeef00";
        let bytes = unhex(s).expect("valid hex");
        assert_eq!(bytes, vec![0xde, 0xad, 0xbe, 0xef, 0x00]);
        // round‑trip check
        assert_eq!(hex(&bytes), s);
    }

    #[test]
    fn test_unhex_odd_length_error() {
        let err = unhex("deadbe").expect_err("odd length should fail");
        assert_eq!(err, "not hex");
    }

    #[test]
    fn test_unhex_non_hex_error() {
        let err = unhex("deadbeez").expect_err("non‑hex char should fail");
        assert_eq!(err, "not hex");
    }

    #[test]
    fn test_unhex_adversarial_input() {
        // Whitespace and Unicode look‑alikes are not ASCII hexdigits → must reject.
        let bad_inputs = [
            " deadbeef",   // leading space
            "deadbeef ",   // trailing space
            "de\u{AD}dbeef", // soft hyphen (non‑ASCII)
            "0xdeadbeef",  // prefix not allowed
            "DEADBEEF\n",  // newline
        ];
        for &s in &bad_inputs {
            let err = unhex(s).expect_err(&format!("input {:?} should be rejected", s));
            assert_eq!(err, "not hex", "failed on input {:?}", s);
        }
    }
}
```
