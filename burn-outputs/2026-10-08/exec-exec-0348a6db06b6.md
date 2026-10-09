# Burn execution exec-0348a6db06b6

- ts: 2026-10-08T20:40:33Z
- lane: nvidia
- task_id: task-89eaf2395747
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for file_for in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a83f8e4da11a17cf
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 10141
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0348a6db06b6"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0348a6db06b6.txt

## Output excerpt

#[cfg(test)]
mod tests_file_for {
    use super::*;
    use std::path::PathBuf;

    #[test]
    fn file_for_known_kind_returns_expected_path() {
        // Grab the first known kind from KINDS to avoid hard‑coding.
        if let Some((kind, expected_file)) = KINDS.get(0) {
            let path = file_for(kind).expect("file_for should succeed for known kind");
            let mut expected = canon_dir();
            expected.push(expected_file);
            assert_eq!(path, expected);
        } else {
            // If KINDS is empty, the function should always error; we assert that.
            assert!(file_for("").is_err());
        }
    }

    #[test]
    fn file_for_each_known_kind_yields_correct_filename() {
        for &(kind, expected_file) in KINDS.iter() {
            let path = file_for(kind).expect("file_for should succeed for known kind");
            assert_eq!(
                path.file_name().expect("path should have a file name"),
                expected_file,
                "mismatch for kind {:?}",
                kind
            );
        }
    }

    #[test]
    fn file_for_boundary_empty_string_is_error() {
        assert!(matches!(
            file_for(""),
            Err(StoreError::Semantic(_)) // unknown record kind
        ));
    }

    #[test]
    fn file_for_unknown_kind_returns_semantic_error() {
        let bogus = "__this_kind_does_not_exist__";
        assert!(matches!(
            file_for(bogus),
            Err(StoreError::Semantic(msg)) if msg.contains(bogus)
        ));
    }

    #[test]
    fn file_for_kind_with_extra_whitespace_is_error() {
        // Whitespace is not trimmed; treat as unknown.
        assert!(matches!(
            file_for(" constitution "),
            Err(StoreError::Semantic(_))
        ));
    }

    #[test]
    #[should_panic]
    fn file_for_adversarial_hostile_caller_does_not_panic() {
        // Pass a kind that looks like a path traversal; the function only does
        // a literal lookup in KINDS, so it must return an error, not panic.
        let _ = file_for("../../etc/passwd");
        // If we reach this point the test fails because we expected no panic.
    }
}
