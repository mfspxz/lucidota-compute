# Burn execution exec-b94c6f506a56

- ts: 2026-10-08T21:11:36Z
- lane: nvidia
- task_id: task-a1a01525d251
- kind: testgen_rs (round 16)
- objective: generate 6 unit tests for unhex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7bde06ac19b7eb33
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16238
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b94c6f506a56"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b94c6f506a56.txt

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
    }

    #[test]
    fn test_unhex_long_even() {
        let s = "deadbeefcafebabe";
        let expected = vec![0xde, 0xad, 0xbe, 0xef, 0xca, 0xfe, 0xba, 0xbe];
        assert_eq!(unhex(s).unwrap(), expected);
    }

    #[test]
    fn test_unhex_odd_length() {
        assert!(unhex("0").is_err());
        assert!(unhex("000").is_err());
    }

    #[test]
    fn test_unhex_non_hex_char() {
        assert!(unhex("0g").is_err());
        assert!(unhex("ff!").is_err());
        assert!(unhex(" ").is_err());
    }

    #[test]
    fn test_unhex_adversarial_malformed() {
        // Alternating valid/invalid to stress error path without panic
        let mut s = String::with_capacity(10_000);
        for _ in 0..5_000 {
            s.push('0');
            s.push('g');
        }
        assert!(unhex(&s).is_err());

        // Very large valid input to ensure no panic and correct allocation
        let mut big = String::with_capacity(2_000_000);
        for _ in 0..1_000_000 {
            big.push('0');
            big.push('0');
        }
        let res = unhex(&big).expect("should succeed");
        assert_eq!(res.len(), 1_000_000);
        assert!(res.iter().all(|&b| b == 0));
    }
}
