#!/usr/bin/env python3
"""C5 TRACE adjudication probe: custody slots (9) of the usable third-pack
TRACE landings. No NIM fired; reads quarantine + staged prompts + ledger +
live source only. RAM-gated cargo deferred where applicable (python probe).

Binding (permutation caution): every slot bound by job id through records
that must agree -- ledger source_job/row/owner, calls.csv
registry_row/full_registry_id/kind, binding-manifest registry_row +
bound_request_sha256 (recomputed over staged bytes), staged prompt "Job ID:"
+ Registry identity JSON (row/registry_id/owner), and content
job_id/registry_id (pinned exceptions below).
Adjudication vs full local source, trace/transport-equivalence angle: per
slot a transport/production anchor and a source-mechanism anchor must both
be present in current source. Excerpt-bound CUSTODY_BLOCKED verdicts are
resolved against full source; operator/custody/live-fire/missing-impl
prerequisites stay blocker-receipts with exact blocker text.
Usage: probe_c5_trace_custody.py [--self-test]
"""
import csv, hashlib, json, re, sys
from pathlib import Path
from collections import Counter
W = Path.home() / "workspace"
THIRD = W / "nim-third-1000-2026-12-24"
# call_id -> (adjudication, status, transport_file, transport_anchor, source_file, source_anchor, blocker_or_residual)
T = {'C5-R087': ('PROVEN', 'integrated-blocker-receipt', 'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-core/src/gate.rs', 'complete', 'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-core/src/gate.rs', 'Done', 'Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA; DECISION-REPORT.md) + git custody landing'), 'C5-R088': ('PROVEN', 'integrated-blocker-receipt', 'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-core/src/identity.rs', 'AlreadyRegistered', 'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-core/src/identity.rs', 'fn revoke', 'Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA; DECISION-REPORT.md) + git custody landing'), 'C5-R180': ('PROVEN', 'integrated-blocker-receipt', 'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-runtime/src/gate_store.rs', 'transaction', 'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-runtime/src/gate_store.rs', 'seal', 'Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA; DECISION-REPORT.md) + git custody landing'), 'C5-R287': ('UNKNOWN', 'integrated-blocker-receipt', 'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-bin/src/main.rs', 'McpStdio', 'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-bin/src/main.rs', 'DefaultDenyPolicy', 'Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA; DECISION-REPORT.md) + git custody landing; engine_node.rs absent from recovered luci2ota-bin (babel_bridge/main/store only)'), 'C5-R261': ('DISPROVEN', 'integrated-blocker-receipt', 'factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/exchange/worker.js', 'CREATE INDEX IF NOT EXISTS', 'factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/exchange/worker.js', 'lease_expiry', 'rollback-only snapshot DISPROVEN as current source; factory-takeover not git - prerequisite: git custody + current-source landing (receipt hash-pinned in compute custody probe); claim-resume truncation was excerpt-bound (worker.js 3529 lines)'), 'C5-R262': ('DISPROVEN', 'integrated-blocker-receipt', 'factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/exchange/worker.js', 'GATE_ORDER', 'factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/exchange/worker.js', 'spend_authority', 'rollback-only snapshot DISPROVEN as current source; factory-takeover not git - prerequisite: git custody + current-source landing (receipt hash-pinned in compute custody probe)'), 'C5-R263': ('DISPROVEN', 'integrated-blocker-receipt', 'factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/exchange/worker.js', 'recordEnvelopeRejection', 'factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/exchange/worker.js', 'checkClaimBinding', 'rollback-only snapshot DISPROVEN as current source; factory-takeover not git - prerequisite: git custody + current-source landing (receipt hash-pinned in compute custody probe); envelope.js verify path absent from rollback exchange dir'), 'C5-R264': ('DISPROVEN', 'integrated-blocker-receipt', 'factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/exchange/worker.js', 'ternary_verdict', 'factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/exchange/worker.js', 'ballot_policy', 'rollback-only snapshot DISPROVEN as current source; factory-takeover not git - prerequisite: git custody + current-source landing (receipt hash-pinned in compute custody probe); distinct-authenticated-witness binding UNKNOWN in snapshot'), 'C5-R265': ('DISPROVEN', 'integrated-blocker-receipt', 'factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/ai-router/ai-router.js', 'readKvLanes', 'factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/ai-router/ai-router.js', 'LANES_KV', 'rollback-only snapshot DISPROVEN as current source; factory-takeover not git - prerequisite: git custody + current-source landing (receipt hash-pinned in compute custody probe); model cited path missing -2026-11-24 suffix, corrected')}
KNOWN = {'C5-R088': 'citation', 'C5-R180': 'citation', 'C5-R265': 'citation', 'C5-R287': 'citation'}
def load():
    led = list(csv.DictReader(open(W / "nim-2000-2026-12-24/integration-ledger.csv")))
    c5 = {r["source_job"]: r for r in led if r["cycle"] == "5"}
    by_call = {r["call_id"]: r for r in led if r["cycle"] == "5"}
    calls = {r["id"]: r for r in csv.DictReader(open(THIRD / "calls.csv"))}
    man = {j["id"]: j for j in json.load(open(THIRD / "binding-manifest.json"))["jobs"]}
    qs = {q["id"]: q for q in (json.loads(l) for l in open(THIRD / "quarantine/results.jsonl"))}
    return c5, by_call, calls, man, qs
def check(row_override=None, anchor_override=None):
    errs, checks = [], 0
    c5, by_call, calls, man, qs = load()
    for cid, (adj, status, tf, ta, sf, sa, note) in T.items():
        slot = by_call.get(cid); checks += 1
        if not slot: errs.append(f"{cid} not in ledger C5"); continue
        jid = slot["source_job"]; q = qs.get(jid); checks += 1
        if not q or q["kind"] != "TRACE" or not q["usable"] or q["finish_reason"] != "stop":
            errs.append(f"{cid} {jid} not usable TRACE in quarantine"); continue
        raw = (THIRD / "staged" / f"{jid}.json").read_bytes()
        staged = json.loads(raw)
        prompt = "\n\n".join(m["content"] for m in staged["messages"])
        m = re.search(r"Registry identity.*?(\{.*?\})\nRow-specific", prompt, re.S)
        reg = json.loads(m.group(1)) if m else {}
        row = row_override if (row_override and cid == sorted(T)[0]) else int(slot["row"])
        for name, ok in [
            ("staged sha", hashlib.sha256(raw).hexdigest() == man[jid]["bound_request_sha256"]),
            ("prompt job id", f"Job ID: {jid}" in prompt),
            ("prompt row", reg.get("row") == row),
            ("prompt registry", reg.get("registry_id") == calls[jid]["full_registry_id"]),
            ("prompt owner", reg.get("owner") == slot["owner"]),
            ("calls row", int(calls[jid]["registry_row"]) == int(slot["row"])),
            ("calls kind", calls[jid]["kind"] == "TRACE"),
            ("manifest row", man[jid]["registry_row"] == int(slot["row"])),
            ("ledger cycle/angle", slot["cycle"] == "5" and slot["angle"].startswith("trace")),
        ]:
            checks += 1
            if not ok: errs.append(f"{cid} {jid} binding: {name}")
        try:
            c = json.loads(q["content"]); checks += 2
            if c.get("job_id") != jid: errs.append(f"{cid} content job_id {c.get('job_id')}")
            if c.get("registry_id") != calls[jid]["full_registry_id"]:
                errs.append(f"{cid} content registry mismatch")
            for cl in c.get("claims") or []:
                f = cl.get("cited_file"); checks += 1
                if f and not (W / f).exists() and cid not in KNOWN:
                    errs.append(f"{cid} cited file missing {f}")
        except Exception:
            checks += 1
            if KNOWN.get(cid) != "unparseable":
                errs.append(f"{cid} content unparseable (unpinned)")
        if anchor_override and cid == sorted(T)[0]: sa = anchor_override
        for name, path, anchor in [("transport", tf, ta), ("source", sf, sa)]:
            checks += 1
            p = W / path
            if not p.exists() or anchor not in p.read_text(errors="ignore"):
                errs.append(f"{cid} {name} anchor missing: {anchor!r} in {path}")
        checks += 1
        if status == "integrated-blocker-receipt" and not note:
            errs.append(f"{cid} blocker-receipt without exact blocker")
    return checks, errs
if __name__ == "__main__":
    if "--self-test" in sys.argv:
        _, e1 = check(row_override=999)
        _, e2 = check(anchor_override="ANCHOR_THAT_DOES_NOT_EXIST_XYZ")
        assert any("prompt row" in e for e in e1), e1
        assert any("source anchor" in e for e in e2), e2
        print("self-test PASS: permuted row binding and bogus anchor both detected")
    checks, errs = check()
    print(f"slots={len(T)} statuses={dict(Counter(v[1] for v in T.values()))} "
          f"adjudication={dict(Counter(v[0] for v in T.values()))}")
    print(f"checks={checks} errors={len(errs)}")
    for e in errs: print("ERR", e)
    sys.exit(1 if errs else 0)
