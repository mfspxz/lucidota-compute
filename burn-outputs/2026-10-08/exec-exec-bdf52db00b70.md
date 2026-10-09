# Burn execution exec-bdf52db00b70

- ts: 2026-10-08T20:43:50Z
- lane: nvidia
- task_id: task-49e9c1ce0e39
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for fmt in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b4ab70caaaed4826
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17701
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-bdf52db00b70"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-bdf52db00b70.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use super::*;
    use std::fmt::Write;

    #[test]
    fn fmt_io_happy() {
        let err = StoreError::Io("msg".into());
        let mut buf = String::new();
        write!(&mut buf, "{}", err).expect("fmt should not fail");
        assert_eq!(buf, "io: msg");
    }

    #[test]
    fn fmt_corrupt_boundary() {
        let err = StoreError::Corrupt {
            file: "".into(),
            line: 0,
            msg: "".into(),
        };
        let mut buf = String::new();
        write!(&mut buf, "{}", err).expect("");
        assert_eq!(buf, "AUDIT FAIL  line 0: ");
    }

    #[test]
    fn fmt_chain_happy() {
        let err = StoreError::Chain {
            file: "store.dat".into(),
            line: 123,
            msg: "link broken".into(),
        };
        let mut buf = String::new();
        write!(&mut buf, "{}", err).expect("");
        assert_eq!(buf, "AUDIT FAIL store.dat chain line 123: link broken");
    }

    #[test]
    fn fmt_error_writer_always_fails() {
        struct Bad;
        impl Write for Bad {
            fn write_str(&mut self, _: &str) -> std::fmt::Result { Err(std::fmt::Error) }
        }
        let err = StoreError::Semantic("x".into());
        let mut w = Bad;
        assert!(write!(&mut w, "{}", err).is_err());
    }

    #[test]
    fn fmt_error_writer_fails_on_second_write() {
        struct Flaky {
            count: usize,
        }
        impl Flaky {
            fn new() -> Self { Flaky { count: 0 } }
        }
        impl Write for Flaky {
            fn write_str(&mut self, s: &str) -> std::fmt::Result {
                self.count += 1;
                if self.count == 2 {
                    Err(std::fmt::
