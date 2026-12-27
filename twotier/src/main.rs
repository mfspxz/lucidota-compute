//! twotier CLI — machine interface to the two-tier routing policy.
//!
//! Subcommands:
//!   route    — task profile JSON on stdin -> {"tier","reason"} on stdout
//!   escalate — attempt outcome JSON on stdin -> decision JSON on stdout
//!   brief    — {"brief","reason","failure_note"} on stdin -> escalated brief on stdout
//!
//! Deterministic: same stdin -> same stdout. No wall-clock reads.
//!
//! Example:
//!   echo '{"task_class":"reasoning","task_id":"t-1"}' | twotier route
//!   echo '{"status":"success","confidence":0.3}' | twotier escalate

use std::io::{self, Read};
use twotier::*;

fn read_stdin() -> String {
    let mut s = String::new();
    io::stdin().read_to_string(&mut s).unwrap_or_default();
    // Fail closed: malformed input must not silently default to the
    // fast lane / clean pass (night lane Q wire found "not json"
    // routing fast with exit 0).
    let t = s.trim();
    if !t.starts_with('{') || !t.ends_with('}') {
        eprintln!("twotier: stdin is not a JSON object");
        std::process::exit(2);
    }
    s
}

/// Minimal JSON field extractor for flat objects. Enough for this CLI's
/// small schemas; returns None when the field is absent. Handles string
/// values ("k":"v"), booleans, numbers, and null.
fn field<'a>(json: &'a str, key: &str) -> Option<&'a str> {
    let needle = format!("\"{}\"", key);
    let mut search = json;
    loop {
        let i = search.find(&needle)?;
        let rest = &search[i + needle.len()..];
        let rest = rest.trim_start();
        if !rest.starts_with(':') {
            search = &rest[1.min(rest.len())..];
            continue;
        }
        let val = rest[1..].trim_start();
        if val.starts_with('"') {
            let end = val[1..].find('"')?;
            return Some(&val[1..1 + end]);
        }
        // number / bool / null: take until , or }
        let end = val
            .find(|c| c == ',' || c == '}')
            .unwrap_or(val.len());
        return Some(val[..end].trim());
    }
}

fn bool_field(json: &str, key: &str) -> bool {
    matches!(field(json, key), Some("true"))
}

fn num_field(json: &str, key: &str) -> Option<f64> {
    field(json, key).and_then(|v| v.parse::<f64>().ok())
}

fn uint_field(json: &str, key: &str) -> Option<u32> {
    field(json, key).and_then(|v| v.parse::<u32>().ok())
}

fn esc(s: &str) -> String {
    s.replace('\\', "\\\\").replace('"', "\\\"")
}

fn cmd_route() {
    let json = read_stdin();
    let profile = TaskProfile {
        task_class: field(&json, "task_class").unwrap_or("").to_string(),
        multi_step_reasoning: bool_field(&json, "multi_step_reasoning"),
        adversarial_verification: bool_field(&json, "adversarial_verification"),
        novel_problem_class: bool_field(&json, "novel_problem_class"),
        task_id: field(&json, "task_id").unwrap_or("").to_string(),
    };
    let d = route_tier(&profile);
    println!(
        "{{\"tier\":\"{}\",\"reason\":\"{}\",\"task_id\":\"{}\"}}",
        d.tier.as_str(),
        d.reason.as_str(),
        esc(&profile.task_id)
    );
}

fn cmd_escalate() {
    let json = read_stdin();
    let status = match field(&json, "status") {
        Some("error") => AttemptStatus::Error,
        Some("success") | None => AttemptStatus::Success,
        Some(other) => {
            eprintln!("twotier: unknown status {other:?}");
            std::process::exit(2);
        }
    };
    let verifier = match field(&json, "verifier") {
        Some("reject") => Some(VerifierVerdict::Reject),
        Some("accept") => Some(VerifierVerdict::Accept),
        _ => None,
    };
    let outcome = AttemptOutcome {
        status,
        confidence: num_field(&json, "confidence"),
        verifier,
        escalation_depth: uint_field(&json, "escalation_depth").unwrap_or(0),
        failure_note: field(&json, "failure_note").map(|s| s.to_string()),
    };
    let config = EscalationConfig {
        confidence_threshold: num_field(&json, "confidence_threshold").unwrap_or(0.5),
        max_escalations: uint_field(&json, "max_escalations").unwrap_or(1),
    };
    match decide_escalation(&outcome, &config) {
        EscalationDecision::Escalate { reason, new_depth } => {
            println!(
                "{{\"decision\":\"escalate\",\"reason\":\"{}\",\"new_depth\":{}}}",
                reason.as_str(),
                new_depth
            );
        }
        EscalationDecision::Stay { reason } => {
            println!(
                "{{\"decision\":\"stay\",\"reason\":\"{}\"}}",
                reason.as_str()
            );
        }
    }
}

fn cmd_brief() {
    let json = read_stdin();
    let brief = field(&json, "brief").unwrap_or("");
    let reason = match field(&json, "reason") {
        Some("execution_failure") => EscalationReason::ExecutionFailure,
        Some("low_confidence") => EscalationReason::LowConfidence {
            confidence: num_field(&json, "confidence").unwrap_or(0.0),
            threshold: num_field(&json, "threshold").unwrap_or(0.5),
        },
        Some("verifier_rejection") => EscalationReason::VerifierRejection,
        Some("budget_exhausted") => EscalationReason::BudgetExhausted,
        Some("clean_pass") | None => EscalationReason::CleanPass,
        Some(other) => {
            eprintln!("twotier: unknown reason {other:?}");
            std::process::exit(2);
        }
    };
    let note = field(&json, "failure_note");
    print!("{}", escalated_brief(brief, &reason, note));
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    match args.get(1).map(|s| s.as_str()) {
        Some("route") => cmd_route(),
        Some("escalate") => cmd_escalate(),
        Some("brief") => cmd_brief(),
        _ => {
            eprintln!("usage: twotier <route|escalate|brief>");
            std::process::exit(2);
        }
    }
}
