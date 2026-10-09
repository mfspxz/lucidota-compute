"""Gemini independent review pass for the 11 governor gates.

Depenaudit H-2 (2026-10-09): OPT-IN RED-TEAM ONLY. This is the slowest,
flakiest link in the review chain — it MUST NEVER gate a release. The
script refuses to run unless GEMINI_REDTEAM_OPTIN=1 is set explicitly.

Routes through adapters/gemini.py (10 RPM hard ceiling via gemini_rpm;
we sleep 7s between calls -> ~8.5 RPM, just under the ceiling).
Each gate gets its own adversarial prompt: different cognition on the
same gates. Results saved to gemini_gate_reviews.json.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

# H-2 guard: opt-in red-team only, never a release gate.
if __name__ == "__main__" and __import__("os").environ.get("GEMINI_REDTEAM_OPTIN") != "1":
    print("gemini_gate_review.py is OPT-IN red-team only (depenaudit H-2).")
    print("Set GEMINI_REDTEAM_OPTIN=1 to run it. It never gates a release.")
    sys.exit(2)

CDIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CDIR))
sys.path.insert(0, str(CDIR / "adapters"))

import gemini as G
import os
MODEL = os.environ.get("GEMINI_REVIEW_MODEL", G.DEFAULT_MODEL)

verdict = json.loads((CDIR / "independent_verdict.json").read_text())

TEMPLATE = """You are an INDEPENDENT adversarial reviewer of a software verification claim. You did not build this system. Do not be charitable.

Claim: a deterministic compute governor always selects the highest-value feasible compute source; same inputs+policy+time = same decision; the proposer cannot bypass allocation.

Gate under review: {gate}
Requirement (must be met): {requirement}
Independent verifier's evidence: {evidence}
Verifier's verdict: {status} — {note}

Your job: attack the verdict.
1. Is the cited evidence sufficient to meet the requirement, or does it merely gesture at it?
2. What is missing, untested, or gameable?
3. What single cheapest test would falsify this gate?

Reply in at most 150 words. FIRST WORD must be AGREE or DISAGREE (with the verifier's verdict). Then numbered reasons. No flattery, no hedging theater."""

out_path = CDIR / "gemini_gate_reviews.json"
reviews = []
if out_path.exists():
    try:
        reviews = json.loads(out_path.read_text())
    except Exception:
        reviews = []
done = {r["gate"] for r in reviews}

for g in verdict["gates"]:
    gate = g["gate"]
    if gate in done:
        print(f"skip {gate} (already reviewed)")
        continue
    prompt = TEMPLATE.format(
        gate=gate, requirement=g["requirement"],
        evidence="; ".join(g["evidence"]) or "(none cited)",
        status=g["status"], note=g["note"])
    try:
        ex = G.execute(model=MODEL, prompt=prompt, max_tokens=400,
                       purpose="independent gate review",
                       task_class="review")
        # Execution -> extract text
        text = ""
        d = ex if isinstance(ex, dict) else getattr(ex, "__dict__", {})
        for k in ("output_text", "text", "result", "output"):
            if d.get(k):
                text = str(d[k]); break
        if not text:
            text = json.dumps(d)[:1500]
    except Exception as e:
        text = f"CALL_FAILED: {e}"
    reviews.append({"gate": gate, "verifier_verdict": g["status"],
                    "gemini_review": text,
                    "reviewed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                                 time.gmtime())})
    out_path.write_text(json.dumps(reviews, indent=1) + "\n")
    print(f"[{gate}] verifier={g['status']} gemini_first_word="
          f"{text.split()[0] if text.split() else '?'}")
    time.sleep(7)

print("wrote", out_path, f"({len(reviews)} reviews)")
