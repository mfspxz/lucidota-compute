# Burn execution exec-82c839e452a5

- ts: 2026-10-08T21:11:45Z
- lane: nvidia
- task_id: task-c39f4d2f6cea
- kind: testgen_rs (round 16)
- objective: generate 6 unit tests for hex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: dd556c3f051cce2b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26054
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-82c839e452a5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-82c839e452a5.txt

## Output excerpt

#[cfg(test)]
mod tests_hex {
    use super::{hex, unhex};

    #[test]
    fn happy_path_empty() {
        assert_eq!(hex(&[]), "");
    }

    #[test]
    fn happy_path_single_byte() {
        assert_eq!(hex(&[0x00]), "00");
        assert_eq!(hex(&[0xff]), "ff");
    }

    #[test]
    fn happy_path_multiple() {
        let data = [0xde, 0xad, 0xbe, 0xef, 0x01, 0x02];
        assert_eq!(hex(&data), "deadbeef0102");
    }

    #[test]
    fn error_path_length() {
        let v = vec![42u8; 13];
        let s = hex(&v);
        assert_eq!(s.len(), v.len() * 2);
    }

    #[test]
    fn error_path_lowercase_only() {
        let bytes = [0xAF, 0xBc, 0x0F];
        let s = hex(&bytes);
        assert!(!s.chars().any(|c| c.is_ascii_uppercase()));
    }

    #[test]
    fn adversarial_hostile_input() {
        // Hostile input: every possible byte value.
        let mut all_bytes = Vec::with_capacity(256);
        for b in 0u8..=255u8 {
            all_bytes.push(b);
        }
        let hexed = hex(&all_bytes);
        assert_eq!(hexed.len(), all_bytes.len() * 2);
        let recovered = unhex(&hexed
