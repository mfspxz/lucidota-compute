# Burn execution exec-5a58ea9ff480

- ts: 2026-10-08T20:19:36Z
- lane: nvidia
- task_id: task-cefacf904084
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for unhex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9e6a483f9ad47bd9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15117
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5a58ea9ff480"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5a58ea9ff480.txt

## Output excerpt

Internal reasoning: brief plan for test cases.

[START OF TEST MODULE]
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
        assert_eq!(unhex("deadbeef").unwrap(), vec![0xde, 0xad, 0xbe, 0xef]);
        assert_eq!(unhex("000102030405").unwrap(), vec![0, 1, 2, 3, 4, 5]);
    }

    #[test]
    fn test_unhex_odd_length_error() {
        assert!(matches!(unhex("0"), Err(_)));
        assert!(matches!(unhex("abc"), Err(_)));
    }

    #[test]
    fn test_unhex_invalid_char_error() {
        assert!(matches!(unhex("0g"), Err(_)));
        assert!(matches!(unhex("zz"), Err(_)));
        assert!(matches!(unhex("0x"), Err(_)));
    }

    #[test]
    fn test_unhex_adversarial_fullwidth_ascii() {
        // Fullwidth characters are not ASCII hex digits → should error
        let fullwidth_zero = '０'; // U+FF10
        let fullwidth_f = 'Ｆ';   // U+FF26
        let s = format!("{}{}", fullwidth_zero, fullwidth_f);
        assert!(matches!(unhex(&s), Err(_)));
    }
}
[END OF TEST MODULE]
