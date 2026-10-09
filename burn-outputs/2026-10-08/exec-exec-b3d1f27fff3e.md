# Burn execution exec-b3d1f27fff3e

- ts: 2026-10-08T20:15:10Z
- lane: nvidia
- task_id: task-b0484f2badb4
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for unhex in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: eea45cdd9fd7d957
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15804
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b3d1f27fff3e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b3d1f27fff3e.txt

## Output excerpt

#[cfg(test)]
mod tests_unhex {
    use super::unhex;

    #[test]
    fn unhex_empty() {
        assert_eq!(unhex("").unwrap(), vec![]);
    }

    #[test]
    fn unhex_single_byte() {
        assert_eq!(unhex("00").unwrap(), vec![0]);
    }

    #[test]
    fn unhex_multiple_bytes() {
        let hex = "deadbeef";
        let expected = vec![0xde, 0xad, 0xbe, 0xef];
        assert_eq!(unhex(hex).unwrap(), expected);
    }

    #[test]
    fn unhex_odd_length_err() {
        assert_eq!(unhex("0af").unwrap_err(), "not hex");
    }

    #[test]
    fn unhex_non_hex_err() {
        assert_eq!(unhex("0g").unwrap_err(), "not hex");
    }

    #[test]
    fn unhex_adversarial_error_message_consistency() {
        let invalid_inputs = [
            "0",          // odd length
            "0x",         // contains non‑hex 'x'
            "zz",         // non‑hex digits
            "00gg",       // mix
            "00\n",       // whitespace (non‑hex)
            "FFg",        // trailing non‑hex
            "00 00",      // space inside
        ];
        for &inp in &invalid_inputs {
            assert_eq!(
                unhex(inp).unwrap_err(),
                "not hex",
                "unexpected error for input {:?}",
                inp
            );
        }
    }
}
