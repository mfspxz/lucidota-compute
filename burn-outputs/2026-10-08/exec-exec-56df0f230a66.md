# Burn execution exec-56df0f230a66

- ts: 2026-10-08T20:19:36Z
- lane: nvidia
- task_id: task-6cee071c6b4f
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for hex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1aea4c2ff302be34
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17372
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-56df0f230a66"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-56df0f230a66.txt

## Output excerpt

#[cfg(test)]
mod tests_hex {
    use super::{hex, unhex};

    #[test]
    fn test_hex_empty() {
        assert_eq!(hex(&[]), "");
    }

    #[test]
    fn test_hex_single_zero() {
        assert_eq!(hex(&[0u8]), "00");
    }

    #[test]
    fn test_hex_large_slice() {
        let data = vec![0u8; 256];
        let encoded = hex(&data);
        assert_eq!(encoded.len(), 256 * 2);
        assert_eq!(encoded, "00".repeat(256));
    }

    #[test]
    fn test_unhex_odd_length() {
        assert!(unhex("abc").is_err());
    }

    #[test]
    fn test_unhex_invalid_char() {
        assert!(unhex("gg").is_err());
    }

    #[test]
    fn test_unhex_hostile_large_input() {
        let mut s = "0".repeat(10_000_000);
        s.push('g');
        match unhex(&s) {
            Err(_) => {}
            Ok(_) => panic!("expected Err"),
        }
    }
}
