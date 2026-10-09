# Burn execution exec-d5ce33717183

- ts: 2026-10-08T20:24:36Z
- lane: nvidia
- task_id: task-ead8a513ca5c
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for fmt in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0ad8fc841a495b63
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26373
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d5ce33717183"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d5ce33717183.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use super::StoreError;

    #[test]
    fn fmt_io_happy() {
        let e = StoreError::Io("disk full".to_string());
        assert_eq!(format!("{}", e), "io: disk full");
    }

    #[test]
    fn fmt_semantic_happy() {
        let e = StoreError::Semantic("invalid record".to_string());
        assert_eq!(format!("{}", e), "semantic: invalid record");
    }

    #[test]
    fn fmt_corrupt_empty_fields() {
        let e = StoreError::Corrupt {
            file: "".to_string(),
            line: 0,
            msg: "".to_string(),
        };
        assert_eq!(format!("{}", e), "AUDIT FAIL  line 0: ");
    }

    #[test]
    fn fmt_chain_with_unicode_and_spaces() {
        let e = StoreError::Chain {
            file: "🗃️ data/ledger.json".to_string(),
            line: 999_999,
            msg: "⚠️  missing signature  ".to_string(),
        };
        let s = format!("{}", e);
        assert_eq!(
            s,
            "AUDIT FAIL 🗃️ data/ledger.json chain line 999999: ⚠️  missing signature  "
        );
    }

    #[test]
    fn fmt_error_path_does_not_panic() {
        // Exercise all variants with extreme inputs; any panic would cause test failure.
        let cases = vec![
            StoreError::Io(std::iter::repeat('x').take(10_000).collect()),
            StoreError::Semantic(std::iter::repeat('z').take(10_000).collect()),
            StoreError::Corrupt {
                file: std::iter::repeat('🚀').take(5_000).collect(),
                line: std::i64::MAX as usize,
                msg: std::iter::repeat('!').take(5_000).collect(),
            },
            StoreError::Chain {
                file: std::iter::repeat('🔗').take(5_000).collect(),
                line: std::i64::MIN as usize,
                msg: std::iter::repeat('?').take(5_000).collect(),
            },
        ];
        for e in cases {
            let _ = format!("{}", e); // should not panic
        }
    }

    #[test]
    fn fmt_adversarial_hostile_message() {
        // Message contains format-like braces, newlines, null bytes (as escaped UTF-8), and huge length.
        let hostile = r"{} {} {} \n \r \u{0000}".repeat(500);
        let e = StoreError::Semantic(hostile.clone());
        let out = format!("{}", e);
        assert_eq!(out, format!("semantic: {}", hostile));
        // Ensure no unintended interpretation of braces.
        assert!(!out.contains("semantic: {} {} {}"));
    }
}
