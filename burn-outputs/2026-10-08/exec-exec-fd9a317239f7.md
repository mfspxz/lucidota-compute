# Burn execution exec-fd9a317239f7

- ts: 2026-10-08T20:24:14Z
- lane: nvidia
- task_id: task-494439c50897
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for short in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 218c466c43243a7d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26820
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fd9a317239f7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fd9a317239f7.txt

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
        let s = "0123456789abcdefghij";
        assert_eq!(short(s), "0123456789ab");
    }

    #[test]
    fn short_unicode_grapheme_boundary() {
        let s = "😀😃😄😁😆😅😂🤣😊😇😈😉😊";
        let expected = "😀😃😄😁😆😅😂🤣😊😇😈😉";
        assert_eq!(short(s), expected);
    }

    #[test]
    fn short_resists_excessive_allocation() {
        let long = std::iter::repeat('x').take(1_000_000).collect::<String>();
        let res = short(&long);
        assert_eq!(res.len(), 12
