# Burn execution exec-fd9edfc5e4ee

- ts: 2026-10-08T21:03:01Z
- lane: nvidia
- task_id: task-088bb75980db
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for short in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 86e7c519fa835ff7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16021
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fd9edfc5e4ee"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fd9edfc5e4ee.txt

## Output excerpt

#[cfg(test)]
mod tests_short {
    use super::short;

    #[test]
    fn short_empty_input() {
        assert_eq!(short(""), "");
    }

    #[test]
    fn short_input_shorter_than_twelve() {
        assert_eq!(short("hello world"), "hello world");
    }

    #[test]
    fn short_input_exactly_twelve() {
        let s = "0123456789ab";
        assert_eq!(short(s), s);
    }

    #[test]
    fn short_input_longer_than_twelve() {
        let s = "0123456789abcdef";
        assert_eq!(short(s), "0123456789ab");
    }

    #[test]
    fn short_handles_unicode_scalars() {
        // 13 emoji (each a single Unicode scalar)
        let s = "😀😃😄😁😆😅😂🤣😊😇😈😉😊";
        let expected = "😀😃😄😁😆😅😂🤣😊😇😈😉";
        assert_eq!(short(s), expected);
    }

    #[test]
    fn short_adversarial_hostile_input() {
        // Mix of ASCII, control characters, zero-width joiner, and repeating pattern
        let hostile = "\u{0000}\u{001B}[31m\u{200D}😀😃😄😁😆😅😂🤣😊😇😈😉😊";
        // Expect first 12 Unicode scalar values
        let expected = "\u{0000}\u{001B}[31m\u{200D}😀😃😄😁😆😅😂🤣😊😇";
        assert_eq!(short(hostile), expected);
    }
}
