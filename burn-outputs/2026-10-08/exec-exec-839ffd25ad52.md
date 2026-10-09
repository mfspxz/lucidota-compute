# Burn execution exec-839ffd25ad52

- ts: 2026-10-08T20:55:08Z
- lane: nvidia
- task_id: task-13865f3d2116
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for unhex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f3aa11d32140d6dc
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14076
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-839ffd25ad52"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-839ffd25ad52.txt

## Output excerpt

#[cfg(test)]
mod tests_unhex {
    use super::unhex;

    #[test]
    fn unhex_empty() {
        assert_eq!(unhex("").unwrap(), Vec::<u8>::new());
    }

    #[test]
    fn unhex_single_byte() {
        assert_eq!(unhex("00").unwrap(), vec![0]);
        assert_eq!(unhex("ff").unwrap(), vec![255]);
        assert_eq!(unhex("0A").unwrap(), vec![10]);
    }

    #[test]
    fn unhex_multiple_bytes() {
        assert_eq!(unhex("deadbeef").unwrap(), vec![0xde, 0xad, 0xbe, 0xef]);
        assert_eq!(unhex("00112233445566778899aabbccddeeff").unwrap(),
            vec![0x00,0x11,0x22,0x33,0x44,0x55,0x66,0x77,0x88,0x99,0xaa,0xbb,0xcc,0xdd,0xee,0xff]);
    }

    #[test]
    fn unhex_odd_length() {
        assert!(unhex("0").is_err());
        assert!(unhex("000").is_err());
    }

    #[test]
    fn unhex_non_hex() {
        assert!(unhex("0g").is_err());
        assert!(unhex("ff gg").is_err());
        assert!(unhex("FF!").is_err());
    }

    #[test]
    fn unhex_adversarial_unicode() {
        assert!(unhex("💀").is_err());
        assert!(unhex("0💀0").is_err());
        let mut s = String::with_capacity(1000);
        for _ in 0..500 {
            s.push('0');
            s.push('💀');
        }
        assert!(unhex(&s).is_err());
    }
}
