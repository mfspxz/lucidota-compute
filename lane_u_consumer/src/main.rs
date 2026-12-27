//! Night lane U consumer for row 80 (leadtime_analytics).
//! Reads {"steps":[{"op":..,"input":..},..]} on stdin, runs every
//! step through the real absurd-leadtime `dispatch` on one ledger
//! (denials are per-step outcomes, never a process abort), and
//! prints one JSON line: {row, codon, results:[{op,ok,output|error}]}.
use absurd_leadtime::{dispatch, AbsurdLeadtime, LeadtimeLedger};
use organelle_host::Organelle;
use std::io::Read;

fn main() {
    let mut raw = String::new();
    std::io::stdin()
        .read_to_string(&mut raw)
        .expect("read stdin");
    let req: serde_json::Value =
        serde_json::from_str(&raw).expect("stdin must be JSON");
    let steps = req
        .get("steps")
        .and_then(|s| s.as_array())
        .expect("steps array required");
    let organelle = AbsurdLeadtime::new();
    let codon = organelle.manifest().codon;
    let mut ledger = LeadtimeLedger::new();
    let mut results = Vec::new();
    for step in steps {
        let op = step
            .get("op")
            .and_then(|o| o.as_str())
            .unwrap_or("")
            .to_string();
        let input = step
            .get("input")
            .cloned()
            .unwrap_or(serde_json::Value::Null);
        match dispatch(&mut ledger, &op, &input) {
            Ok(output) => results.push(serde_json::json!({
                "op": op, "ok": true, "output": output,
            })),
            Err(e) => results.push(serde_json::json!({
                "op": op, "ok": false, "error": e.to_string(),
            })),
        }
    }
    println!(
        "{}",
        serde_json::json!({"row": 80, "codon": codon, "results": results})
    );
}
