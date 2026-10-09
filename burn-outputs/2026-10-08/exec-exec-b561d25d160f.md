# Burn execution exec-b561d25d160f

- ts: 2026-10-08T20:39:44Z
- lane: nvidia
- task_id: task-573df2ae4f4f
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for sha in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: dca9763156d92465
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20624
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b561d25d160f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b561d25d160f.txt

## Output excerpt

#[cfg(test)]
mod tests_sha {
    use super::sha;

    #[test]
    fn empty_input() {
        assert_eq!(sha(""), "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855");
    }

    #[test]
    fn single_ascii_input() {
        assert_eq!(sha("a"), "ca978112ca1bbdcafac231b39a23dc4da786eff8147c4e72b9807785afee48bb");
    }

    #[test]
    fn boundary_long_input() {
        let s = "a".repeat(1024);
        let h = sha(&s);
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn unicode_input() {
        let h = sha("😀");
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn output_contains_only_hex() {
        let h = sha("test");
        assert!(!h.contains('g'));
        assert!(!
