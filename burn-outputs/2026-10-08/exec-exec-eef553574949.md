# Burn execution exec-eef553574949

- ts: 2026-10-08T20:29:07Z
- lane: nvidia
- task_id: task-5a71ddec8865
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for hex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5a7991d1d389bfed
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 7604
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-eef553574949"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-eef553574949.txt

## Output excerpt

#[cfg(test)]
mod tests_hex {
    use super::*;

    #[test]
    fn hex_empty() {
        assert_eq!(hex(&[]), "");
    }

    #[test]
    fn hex_single_byte() {
        assert_eq!(hex(&[0x00]), "00");
        assert_eq!(hex(&[0xFF]), "ff");
    }

    #[test]
    fn hex_boundary_max() {
        let data: Vec<u8> = (0u8..=255).collect();
        let s = hex(&data);
        assert_eq!(s.len(), data.len() * 2);
        // spot‑check a few values
        assert_eq!(&s[0..2], "00");
        assert_eq!(&s[2*254..2*254+2], "fe");
        assert_eq!(&s[2*255..2*255+2], "ff");
    }

    #[test]
    fn unhex_odd_length() {
        assert!(unhex("abc").is_err());
    }

    #[test]
    fn unhex_non_hex() {
        assert!(unhex("zz").is_err());
    }

    #[test]
    fn adversarial_large_input() {
        // Hostile caller supplies a very large slice; hex must not panic.
        let mut v = vec![0u8; 10_000_000]; // 10 MiB
        v[0] = 0xAB;
        v[v.len() - 1] = 0xCD;
        let s = hex(&v);
        assert_eq!(s.len(), v.len() * 2);
        assert_eq!(&s[0..2], "ab");
        assert_eq!(&s[s.len() - 2..], "cd");
    }
}
