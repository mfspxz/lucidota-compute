# Burn execution exec-f00d6d8e52c1

- ts: 2026-10-08T20:35:44Z
- lane: nvidia
- task_id: task-f5bdd939242d
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for hmac_sha256 in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c672681c36d48fae
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20265
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f00d6d8e52c1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f00d6d8e52c1.txt

## Output excerpt

#[cfg(test)]
mod tests_hmac_sha256 {
    use super::{hmac_sha256, ct_eq, sign_bytes, verify_sig_str, SIG_ALG};

    #[test]
    fn test_hmac_sha256_rfc4231_case1() {
        let key = [0x0b; 20];
        let msg = b"Hi There";
        let expected = [
            0xb0, 0x34, 0x4c, 0x61, 0xd8, 0xdb, 0x38, 0x53,
            0x5c, 0xa8, 0xaf, 0xce, 0xaf, 0x0b, 0xf1, 0x2b,
            0x88, 0x1d, 0xc2, 0x00, 0xc9, 0x83, 0x3d, 0xa7,
            0x26, 0xe9, 0x37, 0x6c, 0x2e, 0x32, 0xcf, 0xf7,
        ];
        assert_eq!(hmac_sha256(&key, msg), expected);
    }

    #[test]

