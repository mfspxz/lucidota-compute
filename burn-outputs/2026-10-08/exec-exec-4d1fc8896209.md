# Burn execution exec-4d1fc8896209

- ts: 2026-10-08T20:26:12Z
- lane: nvidia
- task_id: task-66117c49cf20
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for unhex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 469e7b67a39441fd
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24293
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4d1fc8896209"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4d1fc8896209.txt

## Output excerpt

#[cfg(test)]
mod tests_unhex {
    use super::unhex;

    #[test]
    fn test_unhex_empty() {
        assert_eq!(unhex("").unwrap(), Vec::<u8>::new());
    }

    #[test]
    fn test_unhex_two_chars() {
        assert_eq!(unhex("00").unwrap(), vec![0]);
        assert_eq!(unhex("ff").unwrap(), vec![255]);
        assert_eq!(unhex("0F").unwrap(), vec![15]);
    }

    #[test]
    fn test_unhex_long_even() {
        let s = "00".repeat(500); // 1000 characters
        let expected = vec![0u8; 500];
        assert_eq!(unhex(&s).unwrap(), expected);
    }

    #[test]
    fn test_unhex_odd_length() {
        assert!(unhex("0a1").is_err());
    }

    #[test]
    fn test_unhex_non_hex_char() {
        assert!(unhex("0g").is_err());
        assert!(unhex("0 ").is_err()); // space not hexdigit
    }

    #[test]
    fn test_unhex_adversarial_large_input() {
        let s = "deadbeef".repeat(10_000); // 80 000 characters
        let res = unhex(&s);
        assert!(res.is_ok());
        let v = res.unwrap();
        assert_eq!(v.len(), s.len() / 2);
    }
}
