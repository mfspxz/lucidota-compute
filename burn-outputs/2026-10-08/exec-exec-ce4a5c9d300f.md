# Burn execution exec-ce4a5c9d300f

- ts: 2026-10-08T20:56:54Z
- lane: nvidia
- task_id: task-874f04b234e6
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for file_for in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 49b0a86fd978dc9f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15475
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ce4a5c9d300f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ce4a5c9d300f.txt

## Output excerpt

#[cfg(test)]
mod tests_file_for {
    use super::{file_for, StoreError, canon_dir, KINDS};
    use std::path::PathBuf;

    #[test]
    fn file_for_known_kinds() {
        for &(kind, ref filename) in KINDS.iter() {
            let path = file_for(kind).expect("failed to get path for known kind");
            assert_eq!(path.file_name().unwrap().to_string_lossy(), *filename);
        }
    }

    #[test]
    fn file_for_path_under_canon_dir() {
        let kind = KINDS.first().map(|(k, _)| *k).expect("KINDS non-empty");
        let path = file_for(kind).expect("kind should be known");
        let canon = canon_dir();
        assert!(path.starts_with(canon), "path {:?} does not start with canon_dir {:?}", path, canon);
    }

    #[test]
    fn file_for_empty_kind() {
        let err = file_for("").unwrap_err();
        match err {
            StoreError::Semantic(msg) => assert!(msg.contains("unknown record kind")),
            _ => panic!("expected Semantic error, got {:?}", err),
        }
    }

    #[test]
    fn file_for_unknown_kind() {
        let err = file_for("totally_fake_kind").unwrap_err();
        match err {
            StoreError::Semantic(msg) => assert!(msg.contains("unknown record kind")),
            _ => panic!("expected Semantic error, got {:?}", err),
        }
    }

    #[test]
    fn file_for_idempotent() {
        let kind = "constitution";
        let p1 = file_for(kind).expect("first call");
        let p2 = file_for(kind).expect("second call");
        assert_eq!(p1, p2);
    }

    #[test]
    fn file_for_adversarial_input() {
        let weird_kinds = ["constitution/../evil", "constitution\u{0}", "  constitution  "];
        for &k in &weird_kinds {
            match file_for(k) {
                Ok(p) => {
                    let canon = canon_dir();
                    assert!(p.starts_with(canon), "adversarial kind {} produced path escaping canon_dir: {:?}", k, p);
                }
                Err(StoreError::Semantic(msg)) => {
                    assert!(msg.contains("unknown record kind"));
                }
                Err(e) => panic!("unexpected error kind for adversarial input {:?}: {:?}", k, e),
            }
        }
    }
}
