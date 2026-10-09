# Burn execution exec-60ad54828c44

- ts: 2026-10-08T20:30:55Z
- lane: nvidia
- task_id: task-546d720e772c
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for allowed_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 53fb0c4488b8448a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 9800
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-60ad54828c44"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-60ad54828c44.txt

## Output excerpt

#[cfg(test)]
mod tests_allowed_fields {
    use super::allowed_fields;

    #[test]
    fn happy_constitution_fields() {
        let allowed = allowed_fields("constitution");
        assert_eq!(
            allowed,
            &[
                "kind", "id", "statement", "scope", "authority", "enforcement_point",
                "violation_behavior", "evidence_method", "severity", "status",
                "rationale", "rfc_ref", "supersedes",
            ]
        );
    }

    #[test]
    fn happy_contracts_fields() {
        let allowed = allowed_fields("contracts");
        assert_eq!(
            allowed,
            &[
                "kind", "id", "subject", "text", "inputs", "outputs", "errors",
                "authorization", "side_effects", "determinism", "version",
                "evidence_requirements", "constitution", "decisions", "status",
            ]
        );
    }

    #[test]
    fn boundary_unknown_kind_returns_empty() {
        let allowed = allowed_fields("nonexistent");
        assert!(allowed.is_empty());
    }

    #[test]
    fn error_path_slice_is_static() {
        // Ensure the returned slice lives for 'static (no compile‑time error)
        let _: &'static [&'static str] = allowed_fields("decisions");
    }

    #[test]
    fn error_path_elements_are_str_literals() {
        // Verify each element is a &'static str by attempting to store them
        let allowed = allowed_fields("supersessions");
        let _: [&'static str; 4] = [
            allowed[0], allowed[1], allowed[2], allowed[3],
        ];
    }

    #[test]
    fn adversarial_input_with_unicode_and_whitespace() {
        // Strange UTF‑8 and whitespace should not panic; just yield empty slice
        let weird = "😀🚀 \t\n\r";
        let allowed = allowed_fields(weird);
        assert!(allowed.is_empty());
    }
}
