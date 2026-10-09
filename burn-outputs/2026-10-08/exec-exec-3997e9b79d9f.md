# Burn execution exec-3997e9b79d9f

- ts: 2026-10-08T20:42:15Z
- lane: nvidia
- task_id: task-65beefcc84d5
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for unhex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1feda3624307a2f5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18907
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3997e9b79d9f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3997e9b79d9f.txt

## Output excerpt

```rust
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
        assert_eq!(unhex("FF").unwrap(), vec![255]);
        assert_eq!(unhex("ab").unwrap(), vec![0xab]);
        assert_eq!(unhex("AB").unwrap(), vec![0xAB]);
    }

    #[test]
    fn test_unhex_boundary_long() {
        // 256 bytes => 512 hex chars
        let hex: String = (0..256).map(|b| format!("{:02x}", b)).collect();
        let bytes: Vec<u8> = (0..256).collect();
        assert_eq!(unhex(&hex).unwrap(), bytes);
    }

    #[test]
    fn test_unhex_odd_length_err() {
        assert_eq!(unhex("0"), Err("not hex".into()));
        assert_eq!(unhex("000"), Err("not hex".into()));
    }

    #[test]
    fn test_unhex_non_hex_err() {
        assert_eq!(unhex("0g"), Err("not hex".into()));
        assert_eq!(unhex("GG"), Err("not hex".into()));
        assert_eq!(unhex("0x"), Err("not hex".into()));
        assert_eq!(unhex("0 "), Err("not hex".into()));
    }

    #[test]
    fn test_unhex_adversarial_long_valid_hex() {
        // Create a 1 MB hex string (2 MB bytes after conversion) to ensure no panic.
        let len = 1_024 * 1_024; // 1 MB of bytes => 2 MB hex chars
        let hex: String = (0..len).map(|_| "00").collect(); // repeat "00"
        let result = unhex(&hex);
        assert!(result.is_ok());
        let bytes = result.unwrap();
        assert_eq!(bytes.len(), len);
        // all bytes should be zero
        assert!(bytes.iter().all(|&b| b == 0));
    }
}
```
