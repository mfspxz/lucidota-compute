# Burn execution exec-fa44b8830f63

- ts: 2026-10-08T21:09:42Z
- lane: nvidia
- task_id: task-476b83c4d7a2
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for short in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e57c495812794922
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23126
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fa44b8830f63"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fa44b8830f63.txt

## Output excerpt

#[cfg(test)]
mod tests_short {
    use super::short;

    #[test]
    fn test_short_empty() {
        assert_eq!(short(""), "");
    }

    #[test]
    fn test_short_shorter_than_twelve() {
        assert_eq!(short("hello"), "hello");
    }

    #[test]
    fn test_short_exact_twelve() {
        assert_eq!(short("0123456789ab"), "0123456789ab");
    }

    #[test]
    fn test_short_longer_than_twelve() {
        let long = "0123456789abcdefghijklmnopqrstuvwxyz";
        assert_eq!(short(long), "0123456789ab");
    }

    #[test]
    fn test_short_unicode_boundary() {
        let input = "😀😃😄😁😆😅😂🤣😊😇😈😉😊😇";
        assert_eq!(short(input), "😀😃😄😁😆😅😂🤣😊😇😈😉");
    }

    #[test]
    fn test_short_adversarial_huge_input() {
        let huge = "x".repeat(10_000);
        assert_eq!(short(huge), "x".repeat(12));
    }
}
