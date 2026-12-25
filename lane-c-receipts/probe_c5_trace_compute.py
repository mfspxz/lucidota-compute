#!/usr/bin/env python3
"""C5 TRACE adjudication probe: compute slots (16) of the usable third-pack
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
Usage: probe_c5_trace_compute.py [--self-test]
"""
import csv, hashlib, json, re, sys
from pathlib import Path
from collections import Counter
W = Path.home() / "workspace"
THIRD = W / "nim-third-1000-2026-12-24"
# call_id -> (adjudication, status, transport_file, transport_anchor, source_file, source_anchor, blocker_or_residual)
T = {'C5-R218': ('PROVEN', 'integrated', 'compute/cas_claim_proof.py', 'winner', 'compute/queue.py', 'DispatchRecord', 'exactly-one CAS drain winner, dispatched+version1'), 'C5-R219': ('PROVEN', 'integrated', 'compute/router.py', 'decision_hash', 'compute/router.py', 'raise OperatorDispatch', 'deterministic replayable receipts; OperatorDispatch raise exists but decision remains deterministic (model DISPROVEN framing rejected)'), 'C5-R220': ('PROVEN', 'integrated', 'compute/governor.py', 'MAX_GOVERN_DEPTH', 'compute/governor.py', 'MUSE_PROPOSES_GOVERNOR_DISPOSES', 'loop guard + codify + audit shares'), 'C5-R221': ('PROVEN', 'integrated', 'compute/registry.py', 'resolve_evidence', 'compute/registry.py', 'demote_on_register', 'model CUSTODY_BLOCKED excerpt-bound resolved vs full source (CorruptInput, demotion, feasible filter present)'), 'C5-R223': ('PROVEN', 'integrated', 'compute/integrity.py', 'append_chained', 'compute/integrity.py', 'def seal', 'hash-chained append/verify + seal sidecar'), 'C5-R224': ('PROVEN', 'integrated', 'compute/ledger.py', 'UnidentifiedExecutionError', 'compute/ledger.py', 'Cf', 'identity gate incl. Unicode Cf whitespace refusal'), 'C5-R225': ('PROVEN', 'integrated', 'compute/envelope.py', 'def canonical', 'compute/envelope.py', 'HS256', 'residual: authority key file not read in this lane; cross-language oracle not re-run'), 'C5-R226': ('PROVEN', 'integrated', 'compute/dispatch.py', 'deadline', 'compute/dispatch.py', 'falsification', 'past-deadline dispatched/executing -> expired + falsification'), 'C5-R227': ('DISPROVEN', 'integrated-blocker-receipt', 'compute/recovery.py', 'recover_chained_log', 'compute/recovery.py', 'What recovery does NOT do', 'startup recovery admission gate absent: recovery procedures exist but nothing blocks production admission until logs/effects/budget reconciled; prerequisite: implement+wire startup gate with SIGKILL-transition proofs'), 'C5-R228': ('PROVEN', 'integrated', 'compute/court.py', 'REQUEST_COMPLETION_REVIEW', 'compute/court.py', 'mark_done', 'no mark_done; completion verdict from receipt-bound evidence'), 'C5-R229': ('PROVEN', 'integrated', 'compute/independent_verifier.py', 'governor-deterministic-routing', 'compute/independent_verifier.py', 'ESTABLISHED', 'model CUSTODY_BLOCKED excerpt-bound resolved vs full source (11-gate verifier present)'), 'C5-R230': ('PROVEN', 'integrated', 'compute/merge.py', 'war-[a-z0-9-]', 'compute/merge.py', 'OWNERSHIP', 'G1-G6 merge gates refuse loud on failure'), 'C5-R231': ('PROVEN', 'integrated', 'compute/errors.py', 'InputWarning', 'compute/errors.py', 'corrupt', 'consistent corrupt/missing/partial input policy'), 'C5-R232': ('UNKNOWN', 'integrated-blocker-receipt', 'compute/warroom.py', 'def pack', 'compute/warroom.py', 'SELF-AUDIT', 'quarantine content unparseable JSON (Expecting value char 1593); needs refire/repair, no firing in this lane'), 'C5-R233': ('PROVEN', 'integrated', 'compute/adapters/nvidia.py', 'def describe', 'compute/adapters/nvidia.py', 'def execute', "adapters describe/register_<name>/execute (model 'register' naming loose)"), 'C5-R234': ('PROVEN', 'integrated', 'compute/nvidia_rpm.py', 'DEFAULT_RPM = 39', 'compute/nvidia_rpm.py', 'def acquire', '39 RPM rolling-window hard ceiling')}
KNOWN = {'C5-R225': 'citation', 'C5-R232': 'unparseable'}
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
