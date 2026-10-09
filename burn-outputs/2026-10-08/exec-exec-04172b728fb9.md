# Burn execution exec-04172b728fb9

- ts: 2026-10-08T20:27:53Z
- lane: nvidia
- task_id: task-df774567299d
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for required_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 61a46c218f08b036
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23459
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-04172b728fb9"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-04172b728fb9.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_required_fields {
    use super::required_fields;

    #[test]
    fn constitution_happy_path() {
        let expected = &[
            "id", "statement", "scope", "authority", "enforcement_point",
            "violation_behavior", "evidence_method", "severity", "status",
        ];
        assert_eq!(required_fields("constitution"), expected);
    }

    #[test]
    fn contracts_happy_path() {
        let expected = &[
            "id", "subject", "text", "inputs", "outputs", "errors",
            "authorization", "side_effects", "determinism", "version",
            "evidence_requirements", "status",
        ];
        assert_eq!(required_fields("contracts"), expected);
    }

    #[test]
    fn supersessions_boundary() {
        let expected = &["from", "to", "reason"];
        assert_eq!(required_fields("supersessions"), expected);
    }

    #[test]
    fn empty_kind_error_path() {
        assert_eq!(required_fields(""), &[] as &[&str]);
    }

    #[test]
    fn whitespace_kind_error_path() {
        assert_eq!(required_fields("   "), &[] as &[&str]);
    }

    #[test]
    fn adversarial_unicode_kind() {
        // A non‑ASCII, look‑alike string should not match any known kind.
        assert_eq!(required_fields("🚀constitution"), &[] as &[&str]);
    }
}
```

**Hardening pass – deterministic CI checks**

- `constitution_happy_path`: Add a build‑script check that invokes `required_fields("constitution")` and compares the result to the expected slice; fail the build on mismatch.
- `contracts_happy_path`: Same as above for the `"contracts"` case.
- `supersessions_boundary`: Same as above for the `"supersessions"` case.
- `empty_kind_error_path`: Build‑script check that `required_fields("")` returns an empty slice.
- `whitespace_kind_error_path`: Build‑script check that `required_fields("   ")` returns an empty slice.
- `adversarial_unicode_kind`: Build‑script check that `required_fields("🚀constitution")` returns an empty slice (ensures no false match on look‑alike input).
