# Burn execution exec-8dd8e4a5ee76

- ts: 2026-10-08T20:32:33Z
- lane: nvidia
- task_id: task-a1196822510b
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for unhex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 706e3bb9c8849d54
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18295
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8dd8e4a5ee76"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8dd8e4a5ee76.txt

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
    fn test_unhex_boundary_even_length_all_hex() {
        let hex = (0..256).map(|b| format!("{:02x}", b)).collect::<String>();
        let expected: Vec<u8> = (0..256).collect();
        assert_eq!(unhex(&hex).unwrap(), expected);
    }

    #[test]
    fn test_unhex_odd_length_err() {
        assert!(unhex("0").is_err());
        assert!(unhex("000").is_err());
    }

    #[test]
    fn test_unhex_invalid_char_err() {
        assert!(unhex("0g").is_err());
        assert!(unhex("ff!").is_err());
        assert!(unhex(" FF").is_err());
    }

    #[test]
    fn test_unhex_adversarial_large_input_no_panic() {
        let len = 1_000_000; // number of bytes
        let hex: String = (0..len).map(|_| "00").collect();
        let result = unhex(&hex);
        assert!(result.is_ok());
        let vec = result.unwrap();
        assert_eq!(vec.len(), len);
        assert!(vec.iter().all(|&b| b == 0));
    }
}
