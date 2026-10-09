# Burn execution exec-c60ccbc01385

- ts: 2026-10-08T20:51:47Z
- lane: nvidia
- task_id: task-30af9f3f08f4
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for unhex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5710f5fe3c4f0781
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 7890
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c60ccbc01385"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c60ccbc01385.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_unhex {
    use super::unhex;

    #[test]
    fn test_unhex_empty() {
        assert_eq!(unhex("").unwrap(), Vec::new());
    }

    #[test]
    fn test_unhex_single_byte() {
        assert_eq!(unhex("00").unwrap(), vec![0]);
    }

    #[test]
    fn test_unhex_mixed_case() {
        assert_eq!(unhex("AbCd").unwrap(), vec![0xab, 0xcd]);
    }

    #[test]
    fn test_unhex_odd_length() {
        assert_eq!(unhex("0ab"), Err("not hex".to_string()));
    }

    #[test]
    fn test_unhex_non_hex_char() {
        assert_eq!(unhex("0g"), Err("not hex".to_string()));
    }

    #[test]
    fn test_unhex_adversarial_long_invalid() {
        let s = "0".repeat(1_000_001); // odd length, all hex digits but length odd => error
        assert_eq!(unhex(&s), Err("not hex".to_string()));
    }
}
```
