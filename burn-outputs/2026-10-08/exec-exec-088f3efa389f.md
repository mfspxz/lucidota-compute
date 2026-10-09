# Burn execution exec-088f3efa389f

- ts: 2026-10-08T20:55:00Z
- lane: nvidia
- task_id: task-ce25073f5016
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for ct_eq in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: cc4591d9aa210d89
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 9201
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-088f3efa389f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-088f3efa389f.txt

## Output excerpt

#[cfg(test)]
mod tests_ct_eq {
    use super::ct_eq;

    #[test]
    fn test_ct_eq_identical() {
        assert!(ct_eq(b"hello", b"hello"));
    }

    #[test]
    fn test_ct_eq_different_length() {
        assert!(!ct_eq(b"hi", b"hii"));
    }

    #[test]
    fn test_ct_eq_same_length_one_byte_diff() {
        assert!(!ct_eq(b"abc", b"abd"));
    }

    #[test]
    fn test_ct_eq_empty_slices() {
        assert!(ct_eq(&[], &[]));
    }

    #[test]
    fn test_ct_eq_one_empty_other_not() {
        assert!(!ct_eq(b"a", &[]));
    }

    #[test]
    fn test_ct_eq_adversarial_non_utf8() {
        // Hostile caller provides non‑UTF‑8 byte sequences; ct_eq must still compare correctly.
        let a = b"\xde\xad\xbe\xef";
        let b = b"\xde\xad\xbe\xee"; // differs only in last byte
        assert!(!ct_eq(a, b));
        let c = b"\xde\xad\xbe\xef";
        assert!(ct_eq(a, c));
    }
}
