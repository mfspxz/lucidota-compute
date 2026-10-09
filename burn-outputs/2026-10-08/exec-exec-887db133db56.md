# Burn execution exec-887db133db56

- ts: 2026-10-08T20:31:09Z
- lane: nvidia
- task_id: task-2bdfef18b764
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 940a43693121bddb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19421
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-887db133db56"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-887db133db56.txt

## Output excerpt

#[cfg(test)]
mod tests_iso8601 {
    use super::*;

    #[test]
    fn happy_path_epoch_zero() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn happy_path_known_date() {
        assert_eq!(iso8601(1791478800), "2026-10-08T17:00:00Z");
    }

    #[test]
    fn happy_path_max_u64() {
        let s = iso8601(u64::MAX);
        assert_eq!(s.len(), 20);
        assert_eq!(s.as_bytes()[10], b'T');
        assert_eq!(s.as_bytes()[19], b'Z');
        let mut parts = s.split(&['-', 'T', ':'][..]);
        let _y: i64 = parts.next().unwrap().parse().unwrap();
        let m: u32 = parts.next().unwrap().parse().unwrap();
        let d:
