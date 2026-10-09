# Burn execution exec-b9f9f85d2852

- ts: 2026-10-08T20:40:27Z
- lane: nvidia
- task_id: task-7951cfe50894
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for short in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d84b9cdad23b6f97
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 31428
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b9f9f85d2852"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b9f9f85d2852.txt

## Output excerpt

#[cfg(test)]
mod tests_short {
    use super::short;

    #[test]
    fn test_short_empty() {
        assert_eq!(short(""), "");
    }

    #[test]
    fn test_short_exact() {
        let s = "0123456789ab";
        assert_eq!(short(s), s);
    }

    #[test]
    fn test_short_long() {
        let s = "0123456789abcdefghij";
        assert_eq!(short(s), "0123456789ab");
    }

    #[test]
    fn test_short_unicode() {
        let s = "こんにちは世界🌍";
        assert_eq!(short(s), s);
    }

    #[test]
    fn test_short_large_input() {
        let s = "a".repeat(1_000_000);
        let expected = "a".repeat(12);
        assert_eq!(short(s), expected);
    }

    #[test]
    fn test_short_adversarial_combining() {
        let mut s = String::from("a");
        for _ in 0..30 {
            s.push('\u{0301}');
        }
        let expected: String = std::iter::once('a')
            .chain(std::iter::repeat('\u{0301}').take(11))
            .collect();
        assert_eq!(short(s), expected);
    }
}
