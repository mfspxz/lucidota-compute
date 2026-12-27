//! Night lane T wired consumer (rows 185-188, 202).
//! One binary, subcommand per owner mechanism, JSON on stdout,
//! exit 2 on unknown subcommand / bad args (receipted denial at
//! the compute_host boundary). Deterministic, no network, no NIM:
//! exchange-core is exercised only through its pure classify /
//! ballot surface (probe/execute provider lanes unexercised).

use graphapp::classes::{PageRank, PrState};
use graphapp::merge::{
    Conflict, EvidenceClass, EvidenceRef, Governor, GovernorPolicy, Grant, GrantScope,
    GraphSnapshot, MergeKind, MergeProposal, PermissionClass, ProposalPayload,
    PropositionContext, Verdict,
};
use graphapp::selfcorrect::{run_correction_scenario, ScGraph};
use graphapp::sha256::sha256;
use graphapp::{verify_chain, Engine, SequentialBackend};
use serde_json::{json, Value};
use std::collections::BTreeSet;

fn hex(bytes: &[u8]) -> String {
    bytes.iter().map(|b| format!("{b:02x}")).collect()
}

fn small_graph() -> ScGraph {
    let mut g = ScGraph {
        n: 5,
        is_evidence: vec![true, true, false, false, false],
        evidence_value: vec![10, 20, 0, 0, 0],
        layer: vec![0, 0, 1, 1, 2],
        deps: vec![vec![], vec![], vec![0], vec![1], vec![2]],
        dependents: Vec::new(),
    };
    g.finalize();
    g
}

fn ext_refs(n: u8, seed: u8) -> Vec<EvidenceRef> {
    (0..n)
        .map(|i| EvidenceRef {
            digest: sha256(&[seed, i]),
            class: EvidenceClass::External,
        })
        .collect()
}

/// Row 185: adaptive runtime / actor engine — PageRank actor class
/// on the Engine, journal hash-chain verify + tamper detection.
fn graphapp_runtime(ticks: u64) -> Value {
    // Directed ring + chord, 6 nodes; deterministic.
    let edges: Vec<(u32, u32)> = vec![
        (0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0),
        (0, 3), (3, 0), (1, 4), (4, 1),
    ];
    let pr = PageRank::from_edges(6, &edges, 0.85);
    let mut eng = Engine::<_, _, 32>::new(pr, SequentialBackend, 6, |_| PrState::default());
    eng.run(ticks);
    let journal = eng.journal().to_vec();
    let chain_ok = verify_chain(&journal).is_ok();
    let mut tampered = journal.clone();
    if tampered.len() > 2 {
        tampered[1].processed += 1;
    }
    let tamper_detected = verify_chain(&tampered).is_err();
    let ranks: Vec<String> = eng
        .states()
        .iter()
        .map(|s| format!("{:.6}", s.rank))
        .collect();
    let mut order: Vec<u32> = (0..6).collect();
    order.sort_by(|&a, &b| {
        eng.states()[b as usize]
            .rank
            .partial_cmp(&eng.states()[a as usize].rank)
            .unwrap()
    });
    json!({
        "row": 185, "ticks": ticks, "journal_records": journal.len(),
        "chain_ok": chain_ok, "tamper_detected": tamper_detected,
        "dropped": eng.dropped_total(), "ranks": ranks, "top": order[0],
        "head_digest": journal.last().map(|r| hex(&r.digest)),
    })
}

/// Row 186: graph kernels / focal / anytime / dzig subset present
/// in this tree = self-correcting kernel + PageRank dangling mode.
/// (kernels.rs/focal.rs/anytime.rs/dzig.rs named in the registry
/// row are absent from organelles/crates/graphapp — residual.)
fn graphapp_kernels(seed: u64) -> Value {
    let report = run_correction_scenario(SequentialBackend, seed);
    json!({
        "row": 186, "seed": seed, "target": report.target,
        "old_value": report.old_value, "new_value": report.new_value,
        "cone_conclusions": report.cone_conclusions,
        "total_conclusions": report.total_conclusions,
        "recomputed_nodes": report.recomputed_nodes,
        "outside_cone_recomputed": report.outside_cone_recomputed,
        "oracle_mismatches": report.oracle_mismatches,
        "dropped": report.dropped,
        "journal_digests": report.journal_digests.len(),
    })
}

/// Row 187: merge + permission grants — conflict select under an
/// enforcing policy; ungranted and expired-grant proposals refused
/// (PERMISSION-01), valid grant accepted.
fn graphapp_merge() -> Value {
    let snap = GraphSnapshot::from_sc_graph(&small_graph());
    let policy = GovernorPolicy {
        authority: vec![(7, 10), (9, 1)],
        enforce_permissions: true,
        ..Default::default()
    };
    let mut gov = Governor::new(policy);
    let ctx = PropositionContext::default();
    let good = Grant::new(
        7,
        PermissionClass::LogicalInference,
        GrantScope::ContextWide,
        ctx,
        1,
        1,
        None,
        None,
    );
    let expired = Grant::new(
        9,
        PermissionClass::LogicalInference,
        GrantScope::ContextWide,
        ctx,
        1,
        1,
        Some(2),
        None,
    );
    gov.issue_grant(1, good.clone());
    gov.issue_grant(1, expired.clone());
    let mk = |proposer: u32, value: i64, seed: u8, grant_ref: Option<[u8; 32]>| {
        MergeProposal::new(
            proposer,
            MergeKind::CorrectEvidence,
            0,
            PropositionContext::default(),
            ProposalPayload::SetValue { new_value: value },
            0,
            None,
            ext_refs(1, seed),
            Vec::new(),
        )
        .with_grant_ref(grant_ref)
    };
    let a = mk(7, 111, 0xA1, Some(good.grant_id));
    let b = mk(9, 222, 0xB2, Some(expired.grant_id));
    let c = mk(9, 333, 0xC3, None);
    gov.submit(3, a.clone());
    gov.submit(3, b.clone());
    gov.submit(3, c.clone());
    let decisions = gov.select(3, &snap, &BTreeSet::new());
    let verdict = |p: &MergeProposal| -> String {
        match &gov.journal().decision_for(&p.proposal_id).unwrap().verdict {
            Verdict::Accept => "Accept".into(),
            Verdict::Reject { rule, .. } => format!("Reject:{rule}"),
            Verdict::NeedsRebase { onto } => format!("NeedsRebase:{onto}"),
            other => format!("{other:?}"),
        }
    };
    let b_conflicts: Vec<String> = gov
        .journal()
        .decision_for(&b.proposal_id)
        .unwrap()
        .conflicts
        .iter()
        .map(|c| match c {
            Conflict::PolicyViolation { rule } => format!("PolicyViolation:{rule}"),
            Conflict::TargetContention { .. } => "TargetContention".into(),
            other => format!("{other:?}"),
        })
        .collect();
    json!({
        "row": 187, "decisions": decisions.len(),
        "valid_grant": verdict(&a), "expired_grant": verdict(&b),
        "ungranted": verdict(&c), "expired_conflicts": b_conflicts,
        "journal_events": gov.journal().len(),
        "head_digest": hex(&gov.journal().head_digest()),
    })
}

/// Row 188: lowland boundary enforcement — claim validation
/// (genuine / self-signed-empty / wrong pin), tail validation
/// (clean / torn / corrupt), strict key decode (good / non-hex /
/// odd / empty).
fn lowland_boundary() -> Value {
    use lowland::{
        decode_key, validate_claim, validate_tail, ClaimArtifact, Evidence, KeyInput,
        TailVerdict,
    };
    let pin: &[u8] = b"pinned-anchor";
    let ev = [Evidence { payload: b"p", signature: b"sig" }];
    let verify = |e: &Evidence, anchor: &[u8]| anchor == pin && e.signature == b"sig";
    let genuine = validate_claim(
        &ClaimArtifact { claim: Some("c"), embedded_anchor: Some(pin), evidence: &ev },
        pin,
        &verify,
    );
    let empty = validate_claim(
        &ClaimArtifact { claim: Some("c"), embedded_anchor: Some(pin), evidence: &[] },
        pin,
        &verify,
    );
    let wrong_pin = validate_claim(
        &ClaimArtifact {
            claim: Some("c"),
            embedded_anchor: Some(b"attacker-anchor"),
            evidence: &ev,
        },
        pin,
        &verify,
    );
    let no_claim = validate_claim(
        &ClaimArtifact { claim: None, embedded_anchor: Some(pin), evidence: &ev },
        pin,
        &verify,
    );
    let valid_line = |l: &[u8]| l.starts_with(b"{") && l.ends_with(b"}");
    let tail = |bytes: &[u8]| match validate_tail(bytes, &valid_line) {
        TailVerdict::Clean { lines } => format!("Clean:{lines}"),
        TailVerdict::TornTail { valid_lines, valid_prefix_len, dropped_tail_bytes } => {
            format!("TornTail:{valid_lines}:{valid_prefix_len}:{dropped_tail_bytes}")
        }
        TailVerdict::Corrupt { line, byte_offset } => {
            format!("Corrupt:{line}:{byte_offset}")
        }
    };
    json!({
        "row": 188,
        "genuine_proven": genuine.proven,
        "empty_evidence_proven": empty.proven,
        "empty_reasons": format!("{:?}", empty.reasons),
        "wrong_pin_proven": wrong_pin.proven,
        "wrong_pin_reasons": format!("{:?}", wrong_pin.reasons),
        "no_claim_proven": no_claim.proven,
        "tail_clean": tail(b"{\"a\":1}\n{\"b\":2}\n"),
        "tail_torn": tail(b"{\"a\":1}\n{\"b\":"),
        "tail_corrupt": tail(b"{\"a\":1}\nGARBAGE\n{\"b\":2}\n"),
        "key_good_len": decode_key(KeyInput::Text("9f86d081")).map(|v| v.len()).unwrap_or(0),
        "key_nonhex": format!("{:?}", decode_key(KeyInput::Text("zz"))),
        "key_odd": format!("{:?}", decode_key(KeyInput::Text("abc"))),
        "key_empty": format!("{:?}", decode_key(KeyInput::Text(""))),
    })
}

/// Row 202: exchange probe classification + ballot (pure surface;
/// no provider probe/execute call is made).
fn exchange_probe(status: u16, err: &str) -> Value {
    use exchange_core::adapters::classify_http_error;
    use exchange_core::ballot::{ballot_prompt, extract_vote, model_slug, verdict_of_vote};
    let vote = extract_vote("verdict", Some(&json!({"content": "reasoning\nAUTHORIZED"})));
    json!({
        "row": 202, "status": status,
        "class": classify_http_error(status, err),
        "ballot_prompt_len": ballot_prompt("verdict", "ship it?").len(),
        "model_slug": model_slug("nvidia/nemotron-3.5-super-vl-120b-a12b"),
        "vote": vote,
        "verdict": verdict_of_vote("verdict", &vote),
        "version": exchange_core::VERSION,
    })
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let out = match args.get(1).map(|s| s.as_str()) {
        Some("graphapp-runtime") => {
            let ticks: u64 = args.get(2).and_then(|s| s.parse().ok()).unwrap_or(20);
            graphapp_runtime(ticks)
        }
        Some("graphapp-kernels") => {
            let seed: u64 = args.get(2).and_then(|s| s.parse().ok()).unwrap_or(42);
            graphapp_kernels(seed)
        }
        Some("graphapp-merge") => graphapp_merge(),
        Some("lowland-boundary") => lowland_boundary(),
        Some("exchange-probe") => {
            let status: u16 = args.get(2).and_then(|s| s.parse().ok()).unwrap_or(429);
            let err = args.get(3).map(|s| s.as_str()).unwrap_or("");
            exchange_probe(status, err)
        }
        other => {
            eprintln!("unknown subcommand {other:?}");
            std::process::exit(2);
        }
    };
    println!("{}", serde_json::to_string(&out).unwrap());
}
