# Burn execution exec-2e3db952a2ec

- ts: 2026-10-08T20:26:59Z
- lane: nvidia
- task_id: task-feb66858073e
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for now_secs in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5a59743c87d66ec2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22994
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2e3db952a2ec"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2e3db952a2ec.txt

## Output excerpt

#[cfg(test)]
mod tests_now_secs {
    use super::{now_secs, now_ms, parse_iso8601};

    #[test]
    fn test_now_secs_monotonic() {
        let first = now_secs();
        // Sleep a tiny amount to allow the clock to possibly advance.
        std::thread::sleep(std::time::Duration::from_millis(1));
        let second = now_secs();
        assert!(second >= first, "time went backwards: {} -> {}", first, second);
    }

    #[test]
    fn test_now_secs_matches_milliseconds() {
        let secs = now_secs();
        let millis = now_ms();
        // millis/1000 should be either secs or secs+1 due to sub‑second difference.
        let ms_as_secs = millis / 1000;
        assert!(
            ms_as_secs == secs || ms_as_secs == secs + 1,
            "seconds {} inconsistent with milliseconds {}",
            secs,
            millis
        );
    }

    #[test]
    fn test_now_secs_plausible_range() {
        let s = now_secs();
        // Reject timestamps clearly before 2020-01-01.
        assert!(s > 1_577_836_800, "timestamp too old: {}", s);
        // Reject timestamps plausibly beyond year 2100.
        assert!(s < 4_102_444_800, "timestamp too far in future: {}", s);
    }

    #[test]
    fn test_parse_iso8601_rejects_bad_shape() {
        let bad = [
            "2023-01-01T12:00:00",       // missing Z
            "2023-01-01T12:00:00z",      // lower‑case z
            "2023-01-01T12:00:00ZZ",     // extra Z
            "2023-01-01T12:00:00+00:00", // offset
            "not-a-timestamp",
        ];
        for &s in &bad {
            assert!(
                parse_iso8601(s).is_err(),
                "expected error for malformed timestamp {:?}",
                s
            );
        }
    }

    #[test]
    fn test_parse_iso8601_rejects_out_of_range() {
        let bad = [
            "2023-13-01T12:00:00Z", // month >12
            "2023-00-01T12:00:00Z", // month ==0
            "2023-01-32T12:00:00Z", // day >31
            "2023-01-00T12:00:00Z", // day ==0
            "2023-01-01T24:00:00Z", // hour >23
            "2023-01-01T12:60:00Z", // minute >59
            "2023-01-01T12:00:61Z", // second >60 (leap second not allowed)
        ];
        for &s in &bad {
            assert!(
                parse_iso8601(s).is_err(),
                "expected error for out‑of‑range timestamp {:?}",
                s
            );
        }
    }

    #[test]
    fn test_adversarial_now_secs_stress() {
        // A hostile caller might try to cause panic or wrap‑around by rapid calls.
        // Verify that many rapid invocations never panic and never go backwards.
        let mut prev = now_secs();
        for _ in 0..10_000 {
            let cur = now_secs();
            assert!(
                cur >= prev,
                "adversarial stress: time went backwards {} -> {}",
                prev,
                cur
            );
            prev = cur;
        }
    }
}
