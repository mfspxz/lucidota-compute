# Burn execution exec-8b24c272a743

- ts: 2026-10-08T20:13:12Z
- lane: nvidia
- task_id: task-88ce2e2670a0
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for short in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 54e343112bd0a2b1
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17743
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8b24c272a743"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8b24c272a743.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_short {
    use super::short;
    use std::iter;

    #[test]
    fn test_short_empty() {
        assert_eq!(short(""), "");
    }

    #[test]
    fn test_short_exact_twelve() {
        assert_eq!(short("0123456789AB"), "0123456789AB");
    }

    #[test]
    fn test_short_longer() {
        assert_eq!(short("0123456789ABCDEF"), "0123456789AB");
    }

    #[test]
    fn test_short_unicode() {
        // First 12 lowercase Greek letters
        assert_eq!(short("αβγδεζηθικλμνξοπρστυφχψω"), "αβγδεζηθικλμ");
    }

    #[test]
    fn test_short_does_not_panic_on_large_input() {
        let s = "x".repeat(1_000_000);
        let result = short(&s);
        assert_eq!(result.len(), 12);
        assert_eq!(result, "x".repeat(12));
    }

    #[test]
    fn test_short_does_not_panic_on_null_byte() {
        let s = "\0abcdefghijkl\0mnop";
        let expected = "\0abcdefghijkl";
        assert_eq!(short(&s), expected);
    }

    #[test]
    fn test_short_adversarial_combining_marks() {
        let base = 'a';
        let combining = '\u{0301}'; // COMBINING ACUTE ACCENT
        let mut s = String::new();
        s.push(base);
        for _ in 0..100 {
            s.push(combining);
        }
        s.push_str("bcdefghijklmnop");
        let expected: String = iter::once(base)
            .chain(iter::repeat(combining).take(11))
            .collect();
        assert_eq!(short(&s), expected);
    }
}
```
