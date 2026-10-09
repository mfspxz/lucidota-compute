# Burn execution exec-220a390ad26b

- ts: 2026-10-08T20:56:26Z
- lane: nvidia
- task_id: task-13323ed923e8
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for short in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a1dddecfab15e2e8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15990
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-220a390ad26b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-220a390ad26b.txt

## Output excerpt

#[cfg(test)]
mod tests_short {
    use super::short;

    #[test]
    fn short_empty() {
        assert_eq!(short(""), "");
    }

    #[test]
    fn short_less_than_twelve() {
        assert_eq!(short("hello"), "hello");
    }

    #[test]
    fn short_exact_twelve() {
        let s = "0123456789ab";
        assert_eq!(short(s), s);
    }

    #[test]
    fn short_greater_than_twelve() {
        let s = "0123456789abcdef";
        assert_eq!(short(s), "0123456789ab");
    }

    #[test]
    fn short_multibyte_unicode() {
        let s = "😀😃😄😁😆😅😂🤣☺️😊😇";
        let expected = s.chars().take(12).collect::<String>();
        assert_eq!(short(s), expected);
    }

    #[test]
    fn short_error_path_null_byte() {
        // Null char is valid Unicode (U+0000) and allowed in &str
        let s = "\0hello\0world";
        assert_eq!(short(s), "\0hello\0wo");
    }

    #[test]
    fn short_error_path_newline_and_tab() {
        let s = "a\nb\tc\ndefghijklmnop";
        assert_eq!(short(s), "a\nb\tc\ndefgh");
    }

    #[test]
    fn short_adversarial_huge_input() {
        let big = "x".repeat(1_000_000);
        let result = short(&big);
        assert_eq!(result.len(), 12);
        assert_eq!(result, "x".repeat(12));
    }
}
