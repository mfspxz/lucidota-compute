# Burn execution exec-ef9acdc1e1db

- ts: 2026-10-08T20:27:12Z
- lane: nvidia
- task_id: task-097cbc30cbbf
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for short in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6bfd8144ba552850
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11879
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ef9acdc1e1db"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ef9acdc1e1db.txt

## Output excerpt

#[cfg(test)]
mod tests_short {
    use super::short;

    #[test]
    fn happy_path_exact_twelve() {
        let s = "0123456789AB";
        assert_eq!(short(s), s);
    }

    #[test]
    fn happy_path_shorter_than_twelve() {
        let s = "hello";
        assert_eq!(short(s), s);
    }

    #[test]
    fn happy_path_longer_than_twelve() {
        let s = "0123456789ABCDEF";
        assert_eq!(short(s), "0123456789AB");
    }

    #[test]
    fn error_path_empty_input() {
        let s = "";
        assert_eq!(short(s), "");
    }

    #[test]
    fn error_path_null_byte() {
        let s = "\0hello\0world";
        let expected = "\0hello\0worl";
        assert_eq!(short(s), expected);
    }

    #[test]
    fn adversarial_very_long_unicode() {
        let mut s = String::with_capacity(50000);
        for _ in 0..10000 {
            s.push('🦀');
        }
        let result = short(&s);
        assert_eq!(result.len(), 12 * 4);
        assert_eq!(result, "🦀".repeat(12));
    }
}
