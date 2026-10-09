# Burn execution exec-cfaf8e4bd671

- ts: 2026-10-08T20:40:27Z
- lane: nvidia
- task_id: task-2e02de53135e
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for cmd_add_principle in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 518fd39e33fba85d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11680
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-cfaf8e4bd671"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-cfaf8e4bd671.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_add_principle {
    use super::*;
    use std::collections::BTreeMap;

    fn kv(pairs: &[(&str, &str)]) -> BTreeMap<String, String> {
        pairs.iter()
            .cloned()
            .map(|(k, v)| (k.to_string(), v.to_string()))
            .collect()
    }

    #[test]
    fn happy_path_severity_advisory() {
        let input = kv(&[
            ("id", "p1"),
            ("statement", "Principle statement"),
            ("scope", "global"),
            ("authority", "org"),
            ("enforcement_point", "api"),
            ("violation_behavior", "log"),
            ("evidence_method", "audit"),
            ("severity", "advisory"),
        ]);
        assert_eq!(cmd_add_principle(&input), ExitCode::from(0));
    }

    #[test]
    fn happy_path_severity_required() {
        let input = kv(&[
            ("id", "p2"),
            ("statement", "Another principle"),
            ("scope", "module"),
            ("authority", "team"),
            ("enforcement_point", "gateway"),
            ("violation_behavior", "block"),
            ("evidence_method", "scan"),
            ("severity", "required"),
        ]);
        assert_eq!(cmd_add_principle(&input), ExitCode::from(0));
    }

    #[test]
    fn happy_path_severity_non_negotiable() {
        let input = kv(&[
            ("id", "p3"),
            ("statement", "Critical principle"),
            ("scope", "service"),
            ("authority", "sec"),
            ("enforcement_point", "firewall"),
            ("violation_behavior", "alert"),
            ("evidence_method", "ids"),
            ("severity", "non_negotiable"),
        ]);
        assert_eq!(cmd_add_principle(&input), ExitCode::from(0));
    }

    #[test]
    fn error_path_missing_field() {
        let input = kv(&[
            ("id", "p4"),
            ("statement", "Missing scope"),
            // scope omitted intentionally
            ("authority", "auth"),
            ("enforcement_point", "ep"),
            ("violation_behavior", "vb"),
            ("evidence_method", "em"),
            ("severity", "advisory"),
        ]);
        assert_ne!(cmd_add_principle(&input), ExitCode::from(0));
    }

    #[test]
    fn error_path_unknown_key() {
        let input = kv(&[
            ("id", "p5"),
            ("statement", "Stmt"),
            ("scope", "sc"),
            ("authority", "auth"),
            ("enforcement_point", "ep"),
            ("violation_behavior", "vb"),
            ("evidence_method", "em"),
            ("severity", "advisory"),
            ("bogus", "value"), // unknown key
        ]);
        assert_ne!(cmd_add_principle(&input), ExitCode::from(0));
    }

    #[test]
    fn adversarial_extremely_long_values() {
        let huge = "x".repeat(10_000);
        let input = kv(&[
            ("id", &huge),
            ("statement", &huge),
            ("scope", &huge),
            ("authority", &huge),
            ("enforcement_point", &huge),
            ("violation_beha
