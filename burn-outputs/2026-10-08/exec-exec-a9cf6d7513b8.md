# Burn execution exec-a9cf6d7513b8

- ts: 2026-10-08T20:59:44Z
- lane: nvidia
- task_id: task-21a4dd9b80c7
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for short in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 73105cb0a5ddbb16
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18789
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a9cf6d7513b8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a9cf6d7513b8.txt

## Output excerpt

#[cfg(test)]
mod tests_short {
    use super::short;

    #[test]
    fn test_short_exact_12() {
        assert_eq!(short("0123456789abcdef"), "0123456789ab");
    }

    #[test]
    fn test_short_less_than_12() {
        assert_eq!(short("hello"), "hello");
    }

    #[test]
    fn test_short_empty() {
        assert_eq!(short(""), "");
    }

    #[test]
    fn test_short_non_ascii_boundary() {
        // Each emoji is a single Unicode scalar value (4 bytes UTF-8)
        let s = "🚀🌟💡🕒🕓🕔🕕🕖🕗🕘🕙🕚🛑"; // 13 emojis
        assert_eq!(short(s), "🚀🌟💡🕒🕓🕔🕕🕖🕗🕘🕙🕚"); // first 12
    }

    #[test]
    fn test_short_large_input() {
        let long = "x".repeat(10_000);
        assert_eq!(short(&long), "x".repeat(12));
    }

    #[test]
    fn test_short_adversarial_malformed() {
        // Hostile caller supplies a string with many combining characters;
        // the function should still slice by Unicode scalar, not panic.
        let s = "a\u{0301}\u{0302}\u{0303}\u{0304}\u{0305}\u{0306}\u{0307}\u{0308}\u{0309}\u{030a}\u{030b}\u{030c}";
        // First 12 scalars: 'a' + 11 combining marks
        assert_eq!(short(s), "a\u{0301}\u{0302}\u{0303}\u{0304}\u{0305}\u{0306}\u{0307}\u{0308}\u{0309}\u{030a}\u{030b}\u{030c}");
    }
}
