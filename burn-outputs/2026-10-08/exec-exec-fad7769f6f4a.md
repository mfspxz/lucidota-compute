# Burn execution exec-fad7769f6f4a

- ts: 2026-10-08T20:46:44Z
- lane: nvidia
- task_id: task-091ae3919cba
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for short in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 15615fe19a10b60a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19959
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fad7769f6f4a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fad7769f6f4a.txt

## Output excerpt

#[cfg(test)]
mod tests_short {
    use super::*;

    #[test]
    fn short_empty() {
        assert_eq!(short(""), "");
    }

    #[test]
    fn short_exact_twelve() {
        let s = "0123456789ab";
        assert_eq!(short(s), s);
    }

    #[test]
    fn short_longer_than_twelve() {
        let s = "0123456789abcdef";
        assert_eq!(short(s), "0123456789ab");
    }

    #[test]
    fn short_does_not_panic_on_huge_input() {
        let big = "x".repeat(10_000_000);
        assert_eq!(short(&big), "x".repeat(12));
    }

    #[test]
    fn short_handles_null_and_weird_unicode() {
        let s = "\0\u{FFFD}\u{1F600}abcdefgh";
        let expected = "\0\u{FFFD}\u{1F600}abcdefgh";
        assert_eq!(short(s), expected);
    }

    #[test]
    fn short_adversarial_length_check() {
        let hostile = "🚀".repeat(1_000_000);
        let out = short(&hostile);
        assert!(out.chars().count() <= 12);
        assert_eq!(out, hostile.chars().take(12).collect::<String>());
    }
}
