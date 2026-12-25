#!/usr/bin/env python3
"""BREAK C4 final31 + generated2 usable integration probe (rechecked at dispatch).
No firing. Rechecked 2026-12-25: usable-not-integrated in BREAK/generated =
31 BREAK (C4 queued-existing; BREAK usable distinct 280 = 249 prior integrated
+ 31 final, 7 BREAK error attempts remain queued) + 2 generated
(C3-R016/R026, the only usable generated; 4 generated 429s archived).
Binding per BREAK slot by job id: ledger source_job/row/owner, calls.csv
registry_row/full_registry_id/kind, binding-manifest registry_row +
bound_request_sha256 (recomputed), staged prompt Job ID + Registry identity,
content job_id/registry_id. Generated binding: ledger source_job/row/owner/
angle, generated-prompts+index id/cycle/row/angle/source_path/sha256,
quarantine prompt_sha256 recomputed over prompt, usable/stop.
Contents BREAK: 28 PROPOSAL + 1 CUSTODY_BLOCKED (C4-R279) + 2 UNPARSEABLE
(C4-R266/R268, UNKNOWN blocker-receipt). 2 candidate_patches pinned
(C4-R253/R271), none applied, corrupt/fragment (git apply --check fails).
Citation exceptions pinned: C4-R260 x2 'registry identity (inventory
metadata)', C4-R278 'Not answerable' -- not files.
Generated contents: both UNKNOWN wire-consumer verdicts, DISPROVEN vs full
source (Full36 organelle-composition registers dd/cg; surface-mcp/rest/unix
bins build_production_host; device-advertise bin / wreck-graph caller).
Adjudication: mechanism/negative-control anchor per slot in bound owner
source (same-row C6 anchor precedent; presence not acceptance proof,
residual UNKNOWN recorded). PROPOSAL+anchor=PROVEN; excerpt-bound
CUSTODY_BLOCKED/UNKNOWN refuted by full source=DISPROVEN; inherited exact
same-row C6 row-level blocker (git-custody / aggregate acceptance /
evidence-* split / wsig operator-held; slot-specific suffixes stripped)
= integrated-blocker-receipt.
Usage: probe_c4final31_gen2.py [--self-test]
"""
import csv, hashlib, json, re, subprocess, sys, tempfile, os
from collections import Counter
from pathlib import Path
W = Path.home() / "workspace"
THIRD = W / "nim-third-1000-2026-12-24"
BASE = W / "nim-2000-2026-12-24"
UNPARSEABLE = {"C4-R266", "C4-R268"}
PATCH_CORRUPT = {"C4-R253", "C4-R271"}
CITE_PINNED = {("C4-R260", "registry identity (inventory metadata)"), ("C4-R278", "Not answerable")}
# call_id -> [adjudication, status, anchor_file, anchor, blocker_or_residual, name, job, phase]
T = {
 "C3-R016": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/organelle-composition/src/lib.rs",
  "reg!(\"dd\", ref_device_discovery::organelle())",
  "model UNKNOWN wire-consumer excerpt-bound; full source DISPROVES: Full36 organelle-composition registers dd and surface-mcp/rest/unix bins build_production_host; device-advertise production bin also present; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "ref-device-discovery (dd)",
  "GEN-C3-R016",
  "generated"
 ],
 "C3-R026": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/organelle-composition/src/lib.rs",
  "reg!(\"cg\", ref_code_graph_parse::organelle())",
  "model UNKNOWN wire-consumer excerpt-bound; full source DISPROVES: Full36 organelle-composition registers cg and surface-mcp/rest/unix bins build_production_host; wreck-graph enclosing_functions caller also present; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "ref-code-graph-parse (cg)",
  "GEN-C3-R026",
  "generated"
 ],
 "C4-R235": [
  "PROVEN",
  "integrated",
  "compute/burn.py",
  "_pipeline_dryrun_governor",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Burn engine (sustained parallel dispatch supervisor under measured ceilings)",
  "LUC-NIM-1000-0858",
  "BREAK"
 ],
 "C4-R243": [
  "PROVEN",
  "integrated",
  "compute/pipeline/retry.py",
  "read_dead_letters",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Fixed per-class retry policy + dead-letter",
  "LUC-NIM-1000-0866",
  "BREAK"
 ],
 "C4-R251": [
  "PROVEN",
  "integrated",
  "compute/pipeline/wave_reconcile.py",
  "load_falsification_entries",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Wave accounting reconciliation CLI",
  "LUC-NIM-1000-0874",
  "BREAK"
 ],
 "C4-R252": [
  "PROVEN",
  "integrated",
  "compute/pipeline/live_adapters.py",
  "DeepSeekDirectAdapter",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Live provider adapters for pipeline --live mode",
  "LUC-NIM-1000-0875",
  "BREAK"
 ],
 "C4-R253": [
  "PROVEN",
  "integrated",
  "compute/twotier/src/lib.rs",
  "escalated_brief_without_failure_note_still_well_formed",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; candidate_patch corrupt/fragment as supplied (git apply --check fails), pinned unapplied",
  "Two-tier model routing + failure-triggered escalation policy (Rust)",
  "LUC-NIM-1000-0876",
  "BREAK"
 ],
 "C4-R254": [
  "PROVEN",
  "integrated",
  "compute/etl-scaffold/krx-etl/src/pipeline.rs",
  "pipeline",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Typed ETL pipeline scaffold with sealed stage receipts + hash-chained lineage (Rust)",
  "LUC-NIM-1000-0877",
  "BREAK"
 ],
 "C4-R255": [
  "PROVEN",
  "integrated",
  "compute/organelles/adapter.py",
  "handle_statusfile",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Organelle-host surface adapter for compute capabilities (unix-socket JSON-lines)",
  "LUC-NIM-1000-0878",
  "BREAK"
 ],
 "C4-R256": [
  "PROVEN",
  "integrated",
  "compute/operator-artifacts/track-k/gate_runner.py",
  "classify",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Deterministic release-gate evidence collectors + gate evaluator (track-k)",
  "LUC-NIM-1000-0879",
  "BREAK"
 ],
 "C4-R257": [
  "PROVEN",
  "integrated",
  "compute/operator-artifacts/track-g/media-tagger/tagger.py",
  "build_parser",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Track-G operator micro-apps (6 deterministic CLI tools)",
  "LUC-NIM-1000-0880",
  "BREAK"
 ],
 "C4-R258": [
  "PROVEN",
  "integrated",
  "compute/dogfood-inputs/track-c/contactnotes/contactnotes.py",
  "selftest",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Contact-notes dogfood artifact (track-c)",
  "LUC-NIM-1000-0881",
  "BREAK"
 ],
 "C4-R259": [
  "PROVEN",
  "integrated-blocker-receipt",
  "free-compute-fabric/research/write_guard.py",
  "WriteGuardViolation",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)",
  "Guarded JSON dump for research state files (write-guard)",
  "LUC-NIM-1000-0882",
  "BREAK"
 ],
 "C4-R260": [
  "PROVEN",
  "integrated-blocker-receipt",
  "free-compute-fabric/THROUGHPUT-24-7-PLAN.md",
  "trial",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN); citation exception pinned: 2 claims cited_file='registry identity (inventory metadata)' not a file",
  "Free-compute 'machine' research-maintenance loop (per-cycle attack / checkpoint / merge / report script families)",
  "LUC-NIM-1000-0883",
  "BREAK"
 ],
 "C4-R266": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/ctcc-router/worker.js",
  "otDeterministicBatchId",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified; quarantine content unparseable JSON (Expecting ',' delimiter: line 40 column 66 (char 1911)); needs refire/repair, no firing in this lane",
  "Heartbeat Merkle ingest + CoT event router (ctcc-router): shared-secret webhook routing, device batch ingest into D1 heartbeat_log with Merkle cascade and throttled KV latest-root, root/handshake inclusion proofs (proven/disproven + divergent leaf), OwnTracks receiver, ADD-only uid-deduped cot_events",
  "LUC-NIM-1000-0884",
  "BREAK"
 ],
 "C4-R267": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/translink-repeater/gtfsrt.js",
  "parseVehicleDescriptor",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Dependency-free GTFS-Realtime protobuf decoder + TransLink repeater worker",
  "LUC-NIM-1000-0885",
  "BREAK"
 ],
 "C4-R268": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/evidence-w23-24/bkx079/proof-ledger/rs/src/main.rs",
  "cmd_checkpoint",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified; quarantine content unparseable JSON (Extra data: line 49 column 6 (char 4004)); needs refire/repair, no firing in this lane",
  "Proof Ledger PL-1 CLI (Rust): evidence protocol with claim/assert/verify/status/history/audit/export/inspect subcommands, canonical-JSON envelopes, Ed25519 wsign sealing, incremental projections, organelle adapter, probe execution; exit codes 0/1/2/3/4/5 distinguish verified/verification-failed/usage/integrity/schema/probe-error",
  "LUC-NIM-1000-0886",
  "BREAK"
 ],
 "C4-R269": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/queue-exec-parts-w15-16/scratch-A/gis-ws/crates/pt-absurd/src/workflow.rs",
  "sticky_against_later_out_of_window_cancel",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Human spend-intent cancel window (pt-absurd): WAL-first pending intents, recovery-key-only Ed25519 cancellations tethered to tx_hash+intent height, 10-finalized-block window with engine-stamped observed height, sticky cancel, deterministic TxOutcome replay",
  "LUC-NIM-1000-0887",
  "BREAK"
 ],
 "C4-R270": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-spine/src/lib.rs",
  "head_witness_detects_tail_truncation_on_open",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Mneme spine (as-found snapshot): immutable content-hash raw store + ternary assertion graph store with required raw-span provenance and validity intervals, hash-chained sig-sealed receipt chain verified on open, head-witness anti-truncation chain, receipt-order assertion enumeration",
  "LUC-NIM-1000-0888",
  "BREAK"
 ],
 "C4-R271": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-rail/src/lib.rs",
  "settle_licensed_result",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified; candidate_patch corrupt/fragment as supplied (git apply --check fails), pinned unapplied",
  "Mneme rail: cross-scope access adjudication with exactly-bounded single-use per-call tokens (jti = grant handle), replay-as-verdict token redemption, redemption state rebuilt by replaying verified per-scope receipt chains (not process memory); FHE payment leg is a typed Unbuilt stub",
  "LUC-NIM-1000-0889",
  "BREAK"
 ],
 "C4-R272": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-mcp/src/lib.rs",
  "require_granted_scopes",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Mneme MCP surface: gate-first MCP service composing boot/manual_resolve/recall/file_fact over existing Mneme units, per-scope grant validation refusing whole multi-scope calls on any out-of-grant scope, recall manifests appended to the surface's own lucidota-receipt/1 envelope chain",
  "LUC-NIM-1000-0890",
  "BREAK"
 ],
 "C4-R273": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-backfill/src/lib.rs",
  "parse_observed_ms",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Mneme backfill importer: bounded-slice read-only SQLite corpus import into a raw store with provenance refs (ouroboros:chunk:<id>), sha256 integrity refusal, exact reconciliation stored+replayed+refused == rows_read asserted before report",
  "LUC-NIM-1000-0891",
  "BREAK"
 ],
 "C4-R274": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/before-mcp/receipt.server.py",
  "_read_and_validate_journal",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Pre-MCP stdio JSON-RPC servers (Python, stdlib-only): content-addressed receipt store with 18-check verify and provenance chaining; capability-scoped shell (argv allowlist python3/git/curl/jq, constructed env, unprivileged uid drop with truthful DEGRADED reporting); workspace-confined filesystem (no delete, 1 MiB bound); SSRF-guarded web fetch; read-only OwnTracks/lifelog reader with explicit data_source/status/coverage on every result",
  "LUC-NIM-1000-0892",
  "BREAK"
 ],
 "C4-R275": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/rfc-omega-002/competition/candidates/candidate-a/src/main.rs",
  "op_issue_instrument",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "RFC-Omega-002 competition: six candidate signed-SQLite record systems (canonical-JSON append-only rows, ADR-001 chain rule, Ed25519, TUF-profile deployment, stdio JSON-Lines governed adapter durable-before-response) plus a Python competition harness with workloads, gates, ground truth, and vulnerability reference",
  "LUC-NIM-1000-0893",
  "BREAK"
 ],
 "C4-R276": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/throughput/executor.py",
  "assemble_context",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Throughput REDLINE executor + correction check-generation: per-provider RPM/TPM sliding-window governor with 429 park/failover (one retry), resumable step3-results.jsonl dispatch, and a deterministic correction pipeline (compile2/resolver/runner/detcheck) generating checks from corrections",
  "LUC-NIM-1000-0894",
  "BREAK"
 ],
 "C4-R277": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/scratch-verify-wave4-s1718/verify_all.py",
  "run_wo174_fixture",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Destination-gate verifier ports (WO-088/166/167 et al.): typed Lease with per-field mismatch errors, trigger-shape-identical typed intents with occurrence-key replay suppression returning the original operation id, and a batch progress.txt crash-resume checkpoint (tmp+rename, sha-verified staged outputs)",
  "LUC-NIM-1000-0895",
  "BREAK"
 ],
 "C4-R278": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/queue-exec-parts-w15-16/scratch-E2/lib-001-a-star-search/src/lib.rs",
  "a_star_matches_dijkstra_with_zero_heuristic",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified; citation exception pinned: 1 claim cited_file='Not answerable' not a file",
  "Queue library build wave (aggregate, per-crate unverified): 98+ single-purpose Rust library crates built in one queue wave \u2014 a-star-search, a2c-classifier, abba-runner, adhkey-core/crypto/statement/store, admission-gate-v2, adversarial-auditcore, agent-attest, agent-pool, aggregate-view, akv-core/graph/llm, anonymization-router, assembly + assembly phases 1\u201315 + epic, atelier, automation-hook, backup-drill, backwards-lookup-engine, battery-truth, behavioral-anomaly, boot-check, briteideas-core, budgeted-episode, capital-velocity-index, cf-adapter, clockprobe, cognition-hidden-info/voting, command-gate, cs-* and cute-* families, dst-sim, and others",
  "LUC-NIM-1000-0896",
  "BREAK"
 ],
 "C4-R279": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/queue-exec-parts-w15-16/scratch-A/gis-ws/crates/pt-coin/src/lib.rs",
  "empty_tx_is_rejected",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified; model CUSTODY_BLOCKED excerpt-bound, full source present",
  "GIS workspace (aggregate, per-crate unverified): 19-crate Rust workspace \u2014 go-ontology, pt-absurd (recorded separately), pt-api, pt-bridge-matrix, pt-bridge-odin, pt-cli, pt-coin (nullifier/SpentSet confidential-spend core used by pt-absurd), pt-core, pt-db (cancel-window WAL compaction + CAS GC), pt-diff, pt-extract, pt-mcp, pt-oracle, pt-organelle-core, pt-rank, pt-receipts, pt-scrapers, pt-tracker, pt-trufflepig \u2014 plus variant copies in scratch-A2 (gis-tree, pt-oracle, pt-snitch, vancan, vancan-payout) and scratch-B2 (fourthwheel, q351, q352)",
  "LUC-NIM-1000-0897",
  "BREAK"
 ],
 "C4-R280": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/evidence-w17-18/lane-E-wizard-src-asfound-2026-11-24/store.rs",
  "insert_definition",
  "split evidence-* aggregate per harness with acceptance, or retire aggregate row (no single owner tree)",
  "Evidence-stage one-off harnesses and probes (aggregate): per-wave drill/probe/harness scripts across evidence-w11-12\u2026w47-48 \u2014 wizard engine as-found (evidence-w17-18 lane-E: model/store/providers/engine/dsl), sdx-mcp server (evidence-w39-40, 396 lines Rust), matrix-send-location crate with stub-ingest tests (evidence-w31-32), replay-harness crate (evidence-w31-32), EXC/C2X/CCW queue-flush and ballot drills, capability-registry register generators (b2-capability-build gen_registers.py/build_fixtures.py)",
  "LUC-NIM-1000-0898",
  "BREAK"
 ],
 "C4-R282": [
  "PROVEN",
  "integrated",
  "organelles/crates/guardwire/src/lib.rs",
  "r19_sibling_malformed_provenance_refuses_the_run",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Scenario wire (every kernel primitive on one governed wire; frozen ten scenarios)",
  "LUC-NIM-1000-0899",
  "BREAK"
 ],
 "C4-R288": [
  "PROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/tests/lane_c_integration.rs",
  "c1_r065_r286_r288_dispatcher_refuses_without_config",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Executable manual policy (generated-manual clause set compiled + digest-pinned; dispatcher predicate enforcement)",
  "LUC-NIM-1000-0900",
  "BREAK"
 ],
 "C4-R291": [
  "PROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/src/toolerr.rs",
  "agent_projection_never_carries_developer_fields",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Provider error adapter tables (per-provider status normalization + shared kind/retry derivation + Retry-After parsing)",
  "LUC-NIM-1000-0901",
  "BREAK"
 ],
 "C4-R296": [
  "PROVEN",
  "integrated-blocker-receipt",
  "abolish-bureaucracy/starve/governance-loop/governance_loop.py",
  "resolve_production_signature",
  "production signed-pack activation not executed: wsig signing operator-held (Zack); governance-loop source present non-git",
  "eBPF-Jev fixed-point model pack \u2014 S8 dynamic governance loop (signed pack, lease-scoped activation, deterministic gate, drift escalation)",
  "LUC-NIM-1000-0902",
  "BREAK"
 ]
}

def load():
    led = list(csv.DictReader(open(BASE / "integration-ledger.csv")))
    by_call = {r["call_id"]: r for r in led}
    calls = {r["id"]: r for r in csv.DictReader(open(THIRD / "calls.csv"))}
    man = {j["id"]: j for j in json.load(open(THIRD / "binding-manifest.json"))["jobs"]}
    qs = {q["id"]: q for q in (json.loads(l) for l in open(THIRD / "quarantine/results.jsonl"))}
    gen_q = {q["id"]: q for q in (json.loads(l) for l in open(BASE / "generated-quarantine/results.jsonl"))}
    gen_p = {p["id"]: p for p in (json.loads(l) for l in open(BASE / "generated-prompts.jsonl"))}
    gen_i = {r["id"]: r for r in csv.DictReader(open(BASE / "generated-index.csv"))}
    return by_call, calls, man, qs, gen_q, gen_p, gen_i
def resolve(f, man_paths):
    if not f: return None
    p = Path(f)
    if p.is_absolute() and p.exists(): return p
    if (W / f).exists(): return W / f
    for mp in man_paths:
        if mp.endswith("/" + f) or Path(mp).name == Path(f).name:
            return Path(mp) if Path(mp).is_absolute() else W / mp
    return None
def check(row_override=None, anchor_override=None):
    errs, checks, cite_seen = [], 0, set()
    by_call, calls, man, qs, gen_q, gen_p, gen_i = load()
    checks += 3
    if len(T) != 33: errs.append(f"table={len(T)} != 33")
    if Counter(v[7] for v in T.values()) != Counter({"BREAK": 31, "generated": 2}):
        errs.append("phase split != BREAK31+generated2")
    if Counter(v[1] for v in T.values()) != Counter({"integrated": 15, "integrated-blocker-receipt": 18}):
        errs.append(f"status split {Counter(v[1] for v in T.values())} != 15/18")
    if Counter(v[0] for v in T.values()) != Counter({"PROVEN": 28, "DISPROVEN": 3, "UNKNOWN": 2}):
        errs.append(f"adjudication split {Counter(v[0] for v in T.values())} != 28/3/2")
    for cid, (adj, status, af, anchor, note, name, jid, phase) in sorted(T.items()):
        slot = by_call.get(cid); checks += 1
        if not slot: errs.append(f"{cid} not in ledger"); continue
        if slot["source_job"] != jid: errs.append(f"{cid} ledger source_job {slot['source_job']} != {jid}")
        row = row_override if (row_override and cid == sorted(T)[0]) else int(slot["row"])
        if phase == "generated":
            q, p, ix = gen_q.get(jid), gen_p.get(jid), gen_i.get(jid); checks += 1
            if not q or not q["usable"] or q["finish_reason"] != "stop":
                errs.append(f"{cid} {jid} not usable generated in quarantine"); continue
            for nm, ok in [
                ("prompt sha", hashlib.sha256(p["prompt"].encode()).hexdigest() == p["sha256"] == q["prompt_sha256"] == ix["sha256"]),
                ("prompt row", int(p["row"]) == row and int(q["row"]) == int(slot["row"]) and int(ix["row"]) == int(slot["row"])),
                ("cycle", str(p["cycle"]) == str(q["cycle"]) == slot["cycle"] == "3"),
                ("angle", p["angle"] == q["angle"] == slot["angle"] == "wire-consumer"),
                ("source exists", (W / p["source_path"]).exists() and ix["source_path"] == p["source_path"]),
                ("verdict UNKNOWN", "UNKNOWN" in q["content"]),
                ("consumer bins", all(s in (W / "organelles/crates/surface-mcp/src/bin/organelle-mcp-stdio.rs").read_text(errors="ignore") for s in ["build_production_host"])),
            ]:
                checks += 1
                if not ok: errs.append(f"{cid} {jid} binding: {nm}")
        else:
            q = qs.get(jid); checks += 1
            if not q or q["kind"] != phase or not q["usable"] or q["finish_reason"] != "stop":
                errs.append(f"{cid} {jid} not usable {phase} in quarantine"); continue
            raw = (THIRD / "staged" / f"{jid}.json").read_bytes()
            staged = json.loads(raw)
            prompt = "\n\n".join(m["content"] for m in staged["messages"])
            m = re.search(r"Registry identity.*?\n?(\{.*?\})\nRow-specific", prompt, re.S)
            reg = json.loads(m.group(1)) if m else {}
            for nm, ok in [
                ("staged sha", hashlib.sha256(raw).hexdigest() == man[jid]["bound_request_sha256"]),
                ("prompt job id", f"Job ID: {jid}" in prompt),
                ("prompt row", reg.get("row") == row),
                ("prompt registry", reg.get("registry_id") == calls[jid]["full_registry_id"]),
                ("prompt owner", reg.get("owner") == slot["owner"]),
                ("prompt name", reg.get("canonical_name") == name),
                ("calls row", int(calls[jid]["registry_row"]) == int(slot["row"])),
                ("calls kind", calls[jid]["kind"] == phase),
                ("manifest row", int(man[jid]["registry_row"]) == int(slot["row"])),
                ("manifest kind", man[jid]["kind"] == phase),
                ("ledger cycle", slot["cycle"] == "4"),
            ]:
                checks += 1
                if not ok: errs.append(f"{cid} {jid} binding: {nm}")
            man_paths = [s["path"] for s in man[jid].get("sources", [])]
            checks += 1
            if not man_paths or not all((W / p).exists() or Path(p).exists() for p in man_paths):
                errs.append(f"{cid} manifest sources missing on disk: {man_paths}")
            try:
                c = json.loads(q["content"]); checks += 2
                if cid in UNPARSEABLE:
                    errs.append(f"{cid} unparseable pin stale: content now parses, re-adjudicate")
                if c.get("job_id") != jid: errs.append(f"{cid} content job_id {c.get('job_id')}")
                if c.get("registry_id") != calls[jid]["full_registry_id"]:
                    errs.append(f"{cid} content registry mismatch")
                if cid in PATCH_CORRUPT:
                    checks += 1
                    if not c.get("candidate_patch"):
                        errs.append(f"{cid} patch pin stale: candidate_patch gone, re-adjudicate")
                    else:
                        with tempfile.NamedTemporaryFile("w", suffix=".patch", delete=False) as tf:
                            tf.write(c["candidate_patch"]); fn = tf.name
                        r = subprocess.run(["git", "apply", "--check", "--whitespace=nowarn", fn],
                                           cwd=W, capture_output=True, text=True)
                        os.unlink(fn)
                        if r.returncode == 0:
                            errs.append(f"{cid} corrupt patch now applies: pin stale, re-adjudicate")
                elif c.get("candidate_patch"):
                    errs.append(f"{cid} unexpected candidate_patch present")
                for cl in c.get("claims") or []:
                    f = cl.get("cited_file"); checks += 1
                    if not f: continue
                    rp = resolve(f, man_paths)
                    if rp is None or not rp.exists():
                        if (cid, f) in CITE_PINNED: cite_seen.add((cid, f))
                        else: errs.append(f"{cid} cited file unresolved {f}")
                        continue
                    a, b = cl.get("start_line"), cl.get("end_line")
                    if isinstance(a, int) and isinstance(b, int):
                        n = sum(1 for _ in open(rp, errors="ignore")); checks += 1
                        if not (1 <= a <= b <= n + 5):
                            if (cid, f) in CITE_PINNED: cite_seen.add((cid, f))
                            else: errs.append(f"{cid} citation range {a}-{b} vs {f} lines={n}")
            except Exception as e:
                checks += 1
                if cid not in UNPARSEABLE:
                    errs.append(f"{cid} content unparseable: {e}")
        if anchor_override and cid == sorted(T)[0]: anchor = anchor_override
        checks += 1
        p = Path(af) if Path(af).is_absolute() else W / af
        if not p.exists() or anchor.lower() not in p.read_text(errors="ignore").lower():
            errs.append(f"{cid} anchor missing: {anchor!r} in {af}")
        checks += 1
        if status == "integrated-blocker-receipt" and not note:
            errs.append(f"{cid} blocker-receipt without exact blocker")
    checks += 1
    if cite_seen != CITE_PINNED:
        errs.append(f"citation pinned exceptions stale: seen={sorted(cite_seen)} pinned={sorted(CITE_PINNED)}")
    return checks, errs
if __name__ == "__main__":
    if "--self-test" in sys.argv:
        _, e1 = check(row_override=999)
        _, e2 = check(anchor_override="ANCHOR_THAT_DOES_NOT_EXIST_XYZ")
        assert any("prompt row" in e for e in e1), e1
        assert any("anchor missing" in e for e in e2), e2
        print("self-test PASS: permuted row binding and bogus anchor both detected")
    checks, errs = check()
    print(f"slots=33 (C4 BREAK final31 + generated2 usable) statuses={dict(Counter(v[1] for v in T.values()))} "
          f"adjudication={dict(Counter(v[0] for v in T.values()))}")
    print(f"checks={checks} errors={len(errs)}")
    for e in errs: print("ERR", e)
    sys.exit(1 if errs else 0)
