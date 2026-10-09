# Burn execution exec-8d9dbd9bdd04

- ts: 2026-10-08T20:53:35Z
- lane: nvidia
- task_id: task-7bb6fb5ef4c9
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for allowed_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: fb001de8c5387c5d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12595
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8d9dbd9bdd04"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8d9dbd9bdd04.txt

## Output excerpt

#[cfg(test)]
mod tests_allowed_fields {
    use super::allowed_fields;

    #[test]
    fn test_constitution_allowed_fields() {
        let expected = &[
            "kind", "id", "statement", "scope", "authority", "enforcement_point",
            "violation_behavior", "evidence_method", "severity", "status",
            "rationale", "rfc_ref", "supersedes",
        ];
        assert_eq!(allowed_fields("constitution"), expected);
    }

    #[test]
    fn test_contracts_allowed_fields() {
        let expected = &[
            "kind", "id", "subject", "text", "inputs", "outputs", "errors",
            "authorization", "side_effects", "determinism", "version",
            "evidence_requirements", "constitution", "decisions", "status",
        ];
        assert_eq!(allowed_fields("contracts"), expected);
    }

    #[test]
    fn test_decisions_and_supersessions_allowed_fields() {
        let decisions_exp = &[
            "kind", "id", "question", "title", "decision", "alternatives",
            "reason", "evidence", "author", "status", "supersedes",
        ];
        assert_eq!(allowed_fields("decisions"), decisions_exp);

        let supersessions_exp = &["kind", "from", "to", "reason"];
        assert_eq!(allowed_fields("supersessions"), sessions_exp);
    }

    #[test]
    fn test_case_sensitivity_returns_empty() {
        assert!(allowed_fields("Constitution").is_empty());
        assert!(allowed_fields("CONTRACTS").is_empty());
        assert!(allowed_fields("DeCiSiOnS").is_empty());
    }

    #[test]
    fn test_whitespace_or_empty_kind_returns_empty() {
        assert!(allowed_fields("").is_empty());
        assert!(allowed_fields("   ").is_empty());
        assert!(allowed_fields("\t\n").is_empty());
    }

    #[test]
    fn test_adversarial_input_no_panic() {
        let weird = vec!["\0", "\n\t", "constitution\x00extra", "🦀", "constitution🦀", "🦀constitution"];
        for s in weird {
            // Should not panic; just ensure we get a slice (length bounded by max allowed list)
            let slice = allowed_fields(s);
            assert!(slice.len() <= 15); // max length of any allowed list in the code
        }
    }
}
