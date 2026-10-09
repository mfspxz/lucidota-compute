# Burn execution exec-3e080541c06a

- ts: 2026-10-08T20:43:39Z
- lane: nvidia
- task_id: task-c13feae2bafa
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for short in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 915be31057c4362d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28975
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3e080541c06a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3e080541c06a.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_short {
    use super::short;

    #[test]
    fn test_empty() {
        assert_eq!(short(""), "");
    }

    #[test]
    fn test_short_less_than_twelve() {
        assert_eq!(short("hello"), "hello");
        assert_eq!(short("0123456789"), "0123456789"); // 10 characters
    }

    #[test]
    fn test_longer_than_twelve() {
        let s = "0123456789ABCDEF"; // 16 characters
        assert_eq!(short(s), "0123456789AB"); // first 12
    }

    #[test]
    fn test_null_inside() {
        // Embedded null is a valid Unicode scalar (U+0000) and should be treated like any other char.
        let s = "ab\0cd\0ef";
        assert_eq!(short(s), "ab\0cd\0ef"); // length 6 < 12, returns whole string
    }

    #[test]
    fn test_very_long_string() {
        // Create a string longer than reasonable test limits but still manageable.
        let s = "x".repeat(10_000);
        let expected = "x".repeat(12);
        assert_eq!(short(s), expected);
    }

    #[test]
    fn test_adversarial_grapheme_boundary() {
        // String composed of a base character followed by many combining marks.
        // Taking the first 12 Unicode scalar values may split a grapheme cluster,
        // but the function must not panic and must return exactly those 12 scalars.
        let base = 'a';
        let combining = '\u{0301}'; // COMBINING ACUTE ACCENT
        let mut s = String::new();
        s.push(base);
        for _ in 0..20 {
            s.push(combining);
        }
        // Expected: base + first 11 combining marks
        let mut expected = String::new();
        expected.push(base);
        for _ in 0..11 {
            expected.push(combining);
        }
        assert_eq!(short(&s), expected);
    }
}
```
