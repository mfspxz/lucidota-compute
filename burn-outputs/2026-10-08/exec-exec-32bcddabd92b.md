# Burn execution exec-32bcddabd92b

- ts: 2026-10-08T20:23:03Z
- lane: nvidia
- task_id: task-62688208c9c7
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for unhex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b0ad65c0019c2ba9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28525
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-32bcddabd92b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-32bcddabd92b.txt

## Output excerpt

#[cfg(test)]
mod tests_unhex {
    use super::unhex;

    #[test]
    fn test_empty() {
        assert_eq!(unhex("").unwrap(), Vec::<u8>::new());
    }

    #[test]
    fn test_single_byte() {
        assert_eq!(unhex("00").unwrap(), vec![0]);
    }

    #[test]
    fn test_mixed_case() {
        assert_eq!(
            unhex("DeAdBeEf").unwrap(),
            vec![0xde, 0xad, 0xbe, 0xef]
        );
    }

    #[test]
    fn test_odd_length_err() {
        assert!(unhex("0").is_err());
    }

    #[test]
    fn test_non_hex_err() {
        assert!(unhex("0z").is_err());
    }

    #[test]
    fn test_adversarial_long_invalid() {
        let mut s = String::with_capacity(1024);
        for _ in 0..512 {
            s.push('0');
        }
        s.push('g'); // invalid hex digit
        for _ in 0..511 {
            s.push('0');
        }
        assert!(unhex(&s).is_err());
    }
}
