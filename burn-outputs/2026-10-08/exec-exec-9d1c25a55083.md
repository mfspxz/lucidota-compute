# Burn execution exec-9d1c25a55083

- ts: 2026-10-08T21:08:23Z
- lane: nvidia
- task_id: task-26292e617d3e
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for unhex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1cc08aa4e6d68cf7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19622
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9d1c25a55083"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9d1c25a55083.txt

## Output excerpt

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
        assert_eq!(unhex("ff").unwrap(), vec![255]);
        assert_eq!(unhex("Ab").unwrap(), vec![0xAb]);
    }

    #[test]
    fn test_unhex_multiple_bytes() {
        let input = "deadbeefcafe";
        let expected = vec![0xde, 0xad, 0xbe, 0xef, 0xca, 0xfe];
        assert_eq!(unhex(input).unwrap(), expected);
    }

    #[test]
    fn test_unhex_odd_length() {
        assert!(unhex("0").is_err());
        assert!(unhex("123").is_err());
    }

    #[test]
    fn test_unhex_invalid_hex() {
        assert!(unhex("gg").is_err());
        assert!(unhex("0x12").is_err());
        assert!(unhex(" ").is_err());
    }

    #[test]
    fn test_unhex_adversarial_long_nonhex() {
        let mut s = String::with_capacity(10_000);
        s.push_str(&"0".repeat(5000));
        s.push('g');
        s.push_str(&"0".repeat(4999));
        assert!(unhex(&s).is_err());
    }
}
