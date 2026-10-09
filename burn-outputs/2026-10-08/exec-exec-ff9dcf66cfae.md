# Burn execution exec-ff9dcf66cfae

- ts: 2026-10-08T20:49:53Z
- lane: nvidia
- task_id: task-cee1b5d29eb8
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for short in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 32379650ecfd644a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15717
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ff9dcf66cfae"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ff9dcf66cfae.txt

## Output excerpt

#[cfg(test)]
mod tests_short {
    use super::short;

    #[test]
    fn short_empty_input() {
        assert_eq!(short(""), "");
    }

    #[test]
    fn short_short_input() {
        assert_eq!(short("hello"), "hello");
        assert_eq!(short("12345678901"), "12345678901");
    }

    #[test]
    fn short_exact_twelve() {
        let s = "0123456789AB";
        assert_eq!(short(s), s);
    }

    #[test]
    fn short_long_input_no_panic() {
        let s = "x".repeat(1_000_000);
        let expected = "x".repeat(12);
        assert_eq!(short(s), expected);
    }

    #[test]
    fn short_counts_whitespace_as_chars() {
        let s = "\t\n\r Hello\u{00A0}World";
        let expected = "\t\n\r Hello\u{00A0}W";
        assert_eq!(short(s), expected);
    }

    #[test]
    fn short_adversarial_combining_marks() {
        let base = "e\u{0301}";
        let s = base.repeat(10);
        let expected = base.repeat(6);
        assert_eq!(short(s), expected);
    }
}
