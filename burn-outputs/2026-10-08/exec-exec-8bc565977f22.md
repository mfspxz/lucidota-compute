# Burn execution exec-8bc565977f22

- ts: 2026-10-08T20:38:55Z
- lane: nvidia
- task_id: task-dd19214863a0
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for unhex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: baa46559bd59f88c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12478
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8bc565977f22"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8bc565977f22.txt

## Output excerpt

#[cfg(test)]
mod tests_unhex {
    use crate::unhex;

    #[test]
    fn unhex_empty() {
        assert_eq!(unhex("").unwrap(), Vec::<u8>::new());
    }

    #[test]
    fn unhex_single_byte() {
        assert_eq!(unhex("00").unwrap(), vec![0]);
        assert_eq!(unhex("ff").unwrap(), vec![255]);
        assert_eq!(unhex("FF").unwrap(), vec![255]);
    }

    #[test]
    fn unhex_multiple_bytes() {
        let input = "0123456789abcdefABCDEF";
        let expected = vec![
            0x01, 0x23, 0x45, 0x67, 0x89, 0xab, 0xcd, 0xef,
            0xab, 0xcd, 0xef, 0xab, 0xcd, 0xef, 0xab, 0xcd,
        ];
        assert_eq!(unhex(input).unwrap(), expected);
    }

    #[test]
    fn unhex_odd_length_err() {
        assert!(unhex("0").is_err());
        assert!(unhex("000").is_err());
        assert!(unhex("deadbe").is_err());
    }

    #[test]
    fn unhex_non_hex_err() {
        assert!(unhex("0x").is_err());
        assert!(unhex("gg").is_err());
        assert!(unhex("12 34").is_err());
        assert!(unhex("12\n34").is_err());
    }

    #[test]
    fn unhex_adversarial_long_input() {
        // Construct a very long string that is valid hex but exercises memory usage.
        let hex_pair = "ff";
        let repeat = 1_000_000; // 1 MB of hex -> 512 KiB output
        let input = hex_pair.repeat(repeat);
        let result = unhex(&input);
        assert!(result.is_ok());
        let bytes = result.unwrap();
        assert_eq!(bytes.len(), repeat);
        assert!(bytes.iter().all(|&b| b == 0xff));
    }
}
