# Burn execution exec-a1cc7c2cbee4

- ts: 2026-10-08T20:48:35Z
- lane: nvidia
- task_id: task-e6869649dd33
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for unhex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 938aaa5e2d4d31fb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 10533
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a1cc7c2cbee4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a1cc7c2cbee4.txt

## Output excerpt

#[cfg(test)]
mod tests_unhex {
    use super::unhex;

    #[test]
    fn test_unhex_empty() {
        assert_eq!(unhex("").unwrap(), Vec::<u8>::new());
    }

    #[test]
    fn test_unhex_simple() {
        assert_eq!(unhex("00").unwrap(), vec![0]);
        assert_eq!(unhex("ff").unwrap(), vec![255]);
        assert_eq!(unhex("AbCd").unwrap(), vec![0xab, 0xcd]);
    }

    #[test]
    fn test_unhex_boundary_max_byte() {
        assert_eq!(unhex("ff").unwrap(), vec![0xff]);
        let hex = "00".repeat(256);
        assert_eq!(unhex(&hex).unwrap(), vec![0; 256]);
    }

    #[test]
    fn test_unhex_odd_length() {
        assert!(unhex("0a1").is_err());
        assert!(unhex("1").is_err());
    }

    #[test]
    fn test_unhex_invalid_hex() {
        assert!(unhex("0g").is_err());
        assert!(unhex("zz").is_err());
        assert!(unhex("0x").is_err());
    }

    #[test]
    fn test_unhex_adversarial_long_invalid() {
        let mut s = "0".repeat(1_000_000);
        s.push('g');
        assert!(unhex(&s).is_err());
        let mut s2 = "0".repeat(1_000_000);
        s2.insert(500_000, 'g');
        assert!(unhex(&s2).is_err());
    }
}
