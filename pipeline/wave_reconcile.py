#!/usr/bin/env python3
"""Wave accounting reconciliation CLI (RIGOR R-4, R-10).

Given a wave number, reads the defect register
(~/workspace/dogfood/_product-defects.md) and the falsification log
(~/workspace/compute/falsification.jsonl) and emits a reconciliation
table with SEPARATE numbers -- never collapsed into one score:

  new defects, verified closures, reopened defects, standing HIGH,
  class-level coverage, integrity failures, unknown claims.

Rule (rigor_policy.yaml wave_accounting + WAVE-ACCOUNTING.md): nothing
is published about a wave until this reconciliation has run. A wave
finding 20 and closing 0 must not outrank one closing 5.

Usage:
    python3 -m pipeline.wave_reconcile --wave 26 [--out FILE]

Wave matching is heuristic and documented: register headings are
matched on ``wave<N>`` (also ``wave N``); falsification entries are
matched on ``wave<N>`` / ``wave N`` anywhere in the entry, or the
``e<N>-c<k>`` claim-id shape used by track-E fix-verification
entries. The heuristic is printed in the report so a reader can see
exactly what was counted.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REGISTER = Path.home() / "workspace" / "dogfood" / "_product-defects.md"
FALSIFICATION = Path.home() / "workspace" / "compute" / "falsification.jsonl"
WITNESS = Path.home() / "workspace" / "compute" / "falsification.witness.json"

SEVERITIES = ("HIGH", "MEDIUM", "LOW")


def _wave_re(line: str, n: int) -> bool:
    return bool(re.search(rf"\bwave\s?0*{n}\b", line, re.IGNORECASE)
                or re.search(rf"\be{n}-c\d+\b", line, re.IGNORECASE))


def parse_register(text: str) -> list[dict]:
    """Parse ``## `` headings into {line, waves, severity, status}."""
    entries = []
    for m in re.finditer(r"^## (.+)$", text, re.MULTILINE):
        line = m.group(1).strip()
        waves = sorted({int(w) for w in
                        re.findall(r"\bwave\s?0*(\d+)\b", line,
                                   re.IGNORECASE)})
        sev = next((s for s in SEVERITIES
                    if re.search(rf"\b{s}\b", line)), "UNKNOWN")
        has_bypass_words = bool(
            re.search(r"\b(bypassed|re-fixed|reopened|regression)\b",
                      line, re.IGNORECASE))
        if re.search(r"\bRESOLV\w*\b", line, re.IGNORECASE):
            status = "closed"
        elif has_bypass_words:
            status = "reopened-history"
        else:
            status = "standing"
        entries.append({"line": line, "waves": waves, "severity": sev,
                        "status": status,
                        "has_bypass_words": has_bypass_words})
    return entries


def load_falsification_entries(path: Path) -> list[dict]:
    """All entries as (raw_line, fields) pairs; fields = sealed entry."""
    out = []
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        return [{"error": f"cannot read {path}: {exc}"}]
    for ln in raw.split("\n"):
        ln = ln.strip()
        if not ln:
            continue
        try:
            obj = json.loads(ln)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict):
            out.append({"line": ln, "sealed": obj})
    return out


def _entry_fields(sealed: dict) -> dict:
    return sealed.get("entry", {}) if isinstance(sealed, dict) else {}


def reconcile(wave: int) -> dict:
    """Build the reconciliation table for a wave. All counts separate."""
    reg_text = REGISTER.read_text(encoding="utf-8")
    reg = parse_register(reg_text)
    fals = load_falsification_entries(FALSIFICATION)

    wave_heads = [e for e in reg if wave in e["waves"]]
    new_by_sev = {s: 0 for s in SEVERITIES + ("UNKNOWN",)}
    for e in wave_heads:
        new_by_sev[e["severity"]] += 1

    wave_lines = [e for e in fals if "error" not in e
                  and _wave_re(e["line"], wave)]
    fixclaims = [e for e in wave_lines
                 if _entry_fields(e["sealed"]).get("kind") == "fix-claim"]
    verified = [e for e in fixclaims
                if _entry_fields(e["sealed"]).get("evidence_verdict")
                == "PROVEN"]
    supersedes = [e for e in wave_lines
                  if _entry_fields(e["sealed"]).get("kind")
                  == "claim-supersede"
                  or _entry_fields(e["sealed"]).get("supersedes_claim_id")]
    unknown_claims = [e for e in wave_lines
                      if not _entry_fields(e["sealed"]).get("evidence_verdict")]

    class_scopes = {}
    for e in fixclaims:
        sc = _entry_fields(e["sealed"]).get("scope", "UNSET")
        class_scopes[sc] = class_scopes.get(sc, 0) + 1

    # Register-side closure/reopen signals for this wave's defects.
    # A heading that both mentions the wave and carries bypass language
    # counts as reopened for that wave even when it later resolved --
    # the bypass happened IN the wave (e.g. J-001 "bypassed wave6").
    reg_closed = [e for e in wave_heads if e["status"] == "closed"
                  and not e["has_bypass_words"]]
    reg_reopened = [e for e in wave_heads if e["has_bypass_words"]]

    standing_high = [e for e in reg if e["severity"] == "HIGH"
                     and e["status"] != "closed"]

    # Integrity: local chain check only (ledger anchor excluded here;
    # the anchor has its own verdict in the verify path).
    integrity_failures: list[str] = []
    try:
        sys.path.insert(0, str(FALSIFICATION.parent / "pipeline"))
        import falsification as _f
        integrity_failures = _f.verify(
            FALSIFICATION, witness_path=WITNESS, check_ledger=False)
    except Exception as exc:  # never fail the report on the check
        integrity_failures = [f"integrity check errored: {exc}"]

    return {
        "wave": wave,
        "new_defects": {"total": len(wave_heads), "by_severity": new_by_sev},
        "verified_closures": {
            "fix_claim_proven": len(verified),
            "register_closure_claims": len(reg_closed),
            "note": "fix_claim_proven counts kind=fix-claim entries with "
                    "evidence_verdict=PROVEN under the rigor_policy schema "
                    "(0 for pre-policy waves, stated honestly); "
                    "register_closure_claims counts register headings "
                    "marked RESOLVED/RESOLUTION (closure CLAIMS, not "
                    "verified closures).",
        },
        "reopened_defects": {
            "ledger_supersede_records": len(supersedes),
            "register_bypass_history": len(reg_reopened),
        },
        "standing_high": len(standing_high),
        "class_level_coverage": {
            "scopes": class_scopes,
            "note": "fix-claim entries for this wave by scope. Empty "
                    "means no fix-claim entries exist for the wave: "
                    "class-level coverage UNKNOWN, not zero.",
        },
        "integrity_failures": {
            "count": len(integrity_failures),
            "violations": integrity_failures[:10],
            "note": "in-file chain + witness check only; the proof-ledger "
                    "anchor has its own verdict (see verify --no-ledger "
                    "vs ledger_anchor checks).",
        },
        "unknown_claims": len(unknown_claims),
        "heuristic": ("register headings matched on wave<N>/wave N; "
                      "falsification entries matched on wave<N>/wave N "
                      "anywhere in the line or e<N>-c<k> claim-id shape"),
    }


def render_md(t: dict) -> str:
    L = []
    w = t["wave"]
    L.append(f"# Wave {w} reconciliation")
    L.append("")
    L.append(f"Heuristic: {t['heuristic']}")
    L.append("")
    L.append("| metric | value |")
    L.append("|---|---|")
    nd = t["new_defects"]
    L.append(f"| new defects | {nd['total']} "
             f"({', '.join(f'{k}={v}' for k, v in nd['by_severity'].items() if v)}) |")
    vc = t["verified_closures"]
    L.append(f"| verified closures (fix-claim PROVEN) | {vc['fix_claim_proven']} |")
    L.append(f"| register closure claims (unverified) | {vc['register_closure_claims']} |")
    rd = t["reopened_defects"]
    L.append(f"| reopened defects (ledger supersede) | {rd['ledger_supersede_records']} |")
    L.append(f"| reopened defects (register bypass history) | {rd['register_bypass_history']} |")
    L.append(f"| standing HIGH (register-wide) | {t['standing_high']} |")
    cc = t["class_level_coverage"]
    scopes = ", ".join(f"{k}={v}" for k, v in cc["scopes"].items()) or "no data (UNKNOWN)"
    L.append(f"| class-level coverage (fix-claim scopes) | {scopes} |")
    L.append(f"| integrity failures (local chain) | {t['integrity_failures']['count']} |")
    L.append(f"| unknown claims (no evidence verdict) | {t['unknown_claims']} |")
    L.append("")
    L.append("> Rule: these numbers are never collapsed into one score. "
             "A wave finding 20 and closing 0 must not outrank one "
             "closing 5. Publish only after reconciliation "
             "(rigor_policy.yaml wave_accounting).")
    L.append("")
    L.append(f"_verified_closures note:_ {vc['note']}")
    L.append("")
    L.append(f"_class_level_coverage note:_ {cc['note']}")
    L.append("")
    L.append(f"_integrity note:_ {t['integrity_failures']['note']}")
    for v in t["integrity_failures"]["violations"]:
        L.append(f"- {v}")
    return "\n".join(L) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="pipeline.wave_reconcile",
                                 description=__doc__)
    ap.add_argument("--wave", type=int, required=True,
                    help="wave number to reconcile")
    ap.add_argument("--out", default=None,
                    help="write the markdown report to FILE (default: stdout)")
    args = ap.parse_args(argv)
    table = reconcile(args.wave)
    md = render_md(table)
    if args.out:
        Path(args.out).write_text(md, encoding="utf-8")
        print(f"wave {args.wave} reconciliation written to {args.out}")
    else:
        print(md, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
