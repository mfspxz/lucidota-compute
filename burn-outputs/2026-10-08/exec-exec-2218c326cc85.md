# Burn execution exec-2218c326cc85

- ts: 2026-10-08T20:33:45Z
- lane: nvidia
- task_id: task-725ce44569ef
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for short in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 20cc589f404d9b6b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17409
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2218c326cc85"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2218c326cc85.txt

## Output excerpt

#[cfg(test)]
mod tests_short {
    use super::short;

    #[test]
    fn happy_path_exact_len() {
        assert_eq!(short("0123456789ab"), "0123456789ab");
    }

    #[test]
    fn happy_path_shorter() {
        assert_eq!(short("hello"), "hello");
    }

    #[test]
    fn happy_path_longer() {
        assert_eq!(short("0123456789abcdef"), "0123456789ab");
    }

    #[test]
    fn error_path_empty() {
        assert_eq!(short(""), "");
    }

    #[test]
    fn error_path_unicode() {
        let s = "🦀🦀🦀🦀🦀🦀🦀🦀🦀🦀🦀🦀🦀"; // 13 crab emojis
        let expected = s.chars().take(12).collect::<String>();
        assert_eq!(short(s), expected);
    }

    #[test]
    fn adversarial_combining_chars() {
        // "é" = 'e' (U+0065) + COMBINING ACUTE ACCENT (U+0301) -> two chars
        let base = "é".to_string();
        let repeated = base.repeat(10); // 20 chars
        let input = repeated;
        let expected = input.chars().take(12).collect::<String>();
        assert_eq!(short(&input), expected);
    }
}
