#!/usr/bin/env python3
"""gate_runner.py — deterministic release-gate evaluator (Phase 4).

Reads a repo's evidence bundle (secrets.json, license.json, deps.json,
build.json [+ NO_LOCAL_CHECKOUT.json]) plus board metadata, evaluates the
seven mandatory evidence types per the sealed gate rules, and emits
PASS or BLOCKED. Deterministic: same inputs -> same verdict, same order.

Fail-closed: any UNKNOWN or missing mandatory item -> BLOCKED.
The verifier evaluates evidence; it cannot publish. ELIGIBLE (here called
PASS) still requires an explicit authorized release action, which this
tool never takes.

Usage: gate_runner.py <evidence_dir> <board_name> <board_verdict> <out_json>
Exit 0 on a verdict (verdict is in the JSON); exit 2 on usage error.
"""
import hashlib
import json
import os
import sys
from datetime import datetime, timezone

# The seven mandatory evidence types, in fixed evaluation order.
GATES = [
    "pinned_commit",
    "license",
    "provenance",
    "history_secrets",
    "dependencies",
    "build_test",
    "reviewer_decision",
]


def load(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def classify(evidence_dir):
    """Return {gate: (status, detail)} with status in
    PRESENT_VALID / PRESENT_INVALID / MISSING / UNKNOWN."""
    out = {}
    sec = load(os.path.join(evidence_dir, "secrets.json"))
    lic = load(os.path.join(evidence_dir, "license.json"))
    dep = load(os.path.join(evidence_dir, "deps.json"))
    bld = load(os.path.join(evidence_dir, "build.json"))
    nocheckout = os.path.exists(
        os.path.join(evidence_dir, "NO_LOCAL_CHECKOUT.json"))

    # 1. pinned commit
    shas = set()
    for rec in (sec, lic, bld):
        if rec and rec.get("pinned_sha"):
            shas.add(rec["pinned_sha"])
    if nocheckout:
        out["pinned_commit"] = ("UNKNOWN", "no local checkout; nothing pinned")
    elif not shas:
        out["pinned_commit"] = ("UNKNOWN", "no commit SHA recorded by collectors")
    elif len(shas) == 1:
        out["pinned_commit"] = ("PRESENT_VALID", f"pinned {next(iter(shas))[:12]}")
    else:
        out["pinned_commit"] = ("PRESENT_INVALID",
                                 f"collectors disagree: {len(shas)} SHAs")

    # 2. license
    if nocheckout or lic is None:
        out["license"] = ("MISSING", "license evidence not collected")
    else:
        lic_ok = any(c["verdict"] == "PROVEN"
                     for c in lic.get("claims", [])
                     if c["claim"] == "repository carries license terms")
        cc_bad = any(c["verdict"] == "DISPROVEN"
                     for c in lic.get("claims", [])
                     if "Creative-Commons" in c["claim"])
        if cc_bad:
            out["license"] = ("PRESENT_INVALID",
                              "blanket CC text covers code files")
        elif lic_ok:
            out["license"] = ("PRESENT_VALID",
                              f"{len(lic.get('license_files', []))} license file(s)")
        else:
            out["license"] = ("PRESENT_INVALID", "no license file found")

    # 3. provenance
    if nocheckout or lic is None:
        out["provenance"] = ("MISSING", "provenance not collected")
    elif lic.get("contributor_count") is not None:
        out["provenance"] = ("PRESENT_VALID",
                             f"{lic['contributor_count']} contributor(s)")
    else:
        out["provenance"] = ("UNKNOWN", "contributor history unavailable")

    # 4. history secrets
    if nocheckout or sec is None:
        out["history_secrets"] = ("MISSING", "secret scan not run")
    elif sec.get("verdict") == "PROVEN":
        out["history_secrets"] = ("PRESENT_VALID", "clean scan")
    elif sec.get("verdict") == "DISPROVEN":
        out["history_secrets"] = ("PRESENT_INVALID",
                                  f"{sec.get('tier1_hits', 0)} credential-pattern hits")
    else:
        out["history_secrets"] = ("UNKNOWN", sec.get("reason", "scan inconclusive"))

    # 5. dependencies
    if nocheckout or dep is None:
        out["dependencies"] = ("MISSING", "dependency inventory not collected")
    elif dep.get("verdict") == "PROVEN":
        out["dependencies"] = ("PRESENT_VALID",
                               f"{dep.get('total_dep_entries', 0)} entries")
    else:
        out["dependencies"] = ("UNKNOWN", dep.get("reason", "no manifests"))

    # 6. build + test
    if nocheckout or bld is None:
        out["build_test"] = ("MISSING", "build evidence not collected")
    elif bld.get("verdict") == "PROVEN":
        out["build_test"] = ("PRESENT_VALID",
                             f"exit 0 via {bld['tool'].get('build_system')}")
    elif bld.get("verdict") == "DISPROVEN":
        out["build_test"] = ("PRESENT_INVALID",
                             f"exit {bld.get('exit_code')}")
    else:
        out["build_test"] = ("UNKNOWN", bld.get("reason", "build inconclusive"))

    # 7. reviewer decision — a sealed override record may flip
    # UNKNOWN/MISSING gates to PRESENT_VALID, attributed. It may never
    # flip PRESENT_INVALID (remediation + re-collection is required).
    override = load(os.path.join(evidence_dir, "reviewer-decision.json"))
    applied = []
    if override and isinstance(override, dict):
        out["reviewer_decision"] = ("PRESENT_VALID",
                                    f"sealed override by {override.get('reviewer', '?')}")
        for ov in override.get("overrides", []):
            gate = ov.get("gate")
            if gate not in out or gate == "reviewer_decision":
                continue
            status, detail = out[gate]
            if status in ("UNKNOWN", "MISSING"):
                out[gate] = ("PRESENT_VALID",
                             f"reviewer override: {ov.get('reason', '')[:80]}")
                applied.append(gate)
    else:
        out["reviewer_decision"] = ("MISSING",
                                    "no sealed reviewer decision on file")
    return out, applied


def main():
    if len(sys.argv) < 5:
        print('usage: gate_runner.py <evidence_dir> <board_name> '
              '<board_verdict> <out_json>', file=sys.stderr)
        return 2
    evidence_dir, board_name, board_verdict, out = sys.argv[1:5]
    started = datetime.now(timezone.utc).isoformat()
    statuses, overrides_applied = classify(evidence_dir)
    findings = []
    for gate in GATES:  # fixed order -> stable output
        status, detail = statuses[gate]
        if status != "PRESENT_VALID":
            findings.append({"gate": gate, "status": status,
                             "detail": detail})
    verdict = "PASS" if not findings else "BLOCKED"
    record = {
        "tool": {"name": "gate_runner.py", "version": "1.0",
                 "command": f"gate_runner.py {evidence_dir}",
                 "spec": "sealed gate rules run-20261010T101849Z"},
        "repo": board_name,
        "board_recommendation": board_verdict,
        "gate_statuses": {g: {"status": s, "detail": d}
                          for g, (s, d) in statuses.items()},
        "overrides_applied": overrides_applied,
        "verdict": verdict,
        "findings": findings,
        "note": ("PASS requires an explicit authorized release action; "
                 "this tool never publishes."),
        "evaluated_at": started,
    }
    with open(out, "w") as f:
        json.dump(record, f, indent=1)
    h = hashlib.sha256(open(out, "rb").read()).hexdigest()
    print(json.dumps({"verdict": verdict, "sha256": h,
                      "findings": len(findings)}))


if __name__ == "__main__":
    sys.exit(main())
