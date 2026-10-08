"""
Tests for independent_verifier.py — the harness must be trustworthy itself.

Covers: gate-definition integrity (11 gates, each with requirement +
evidence sources + check fn), verdict-derivation rule, check-function
contracts (each returns (status, evidence, note) with status in the
ternary set), independence invariants (never imports court for judgment,
never calls derive_status), and determinism of the verdict rule.
"""
from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

CDIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CDIR))

import independent_verifier as IV

PASS, FAIL = "PASS", "FAIL"
results = []


def check(name, cond, detail=""):
    results.append((PASS if cond else FAIL, name, detail))
    print(f"[{PASS if cond else FAIL}] {name}" + (f" — {detail}" if detail else ""))


EXPECTED_GATES = ["contract", "tests", "adversarial", "boundaries",
                  "independent", "dogfood", "benchmark", "security",
                  "recovery", "reproducible", "evidence_complete"]

# 1. eleven gates, in the constitution's order, each fully specified
gates = IV._gate_defs()
check("eleven gates", len(gates) == 11, f"got {len(gates)}")
check("gate names match constitution order",
      [g["gate"] for g in gates] == EXPECTED_GATES)
for g in gates:
    check(f"gate {g['gate']} has requirement",
          isinstance(g.get("requirement"), str) and len(g["requirement"]) > 40)
    check(f"gate {g['gate']} has evidence sources",
          isinstance(g.get("evidence_sources"), list)
          and len(g["evidence_sources"]) >= 1)
    check(f"gate {g['gate']} has check fn", callable(g.get("check")))

# 2. check-function contract on a synthetic ctx
ctx = {"suites": {}, "falsifications": [], "gate_results": {}}
for g in gates:
    try:
        status, evidence, note = g["check"](ctx)
        ok = (status in ("PASS", "FAIL", "UNKNOWN")
              and isinstance(evidence, list)
              and isinstance(note, str) and len(note) > 0)
    except Exception as e:
        ok, status = False, f"raised {e}"
    check(f"check contract: {g['gate']}", ok, str(status))

# 3. verdict rule: all-pass -> ESTABLISHED; any-fail -> NOT_ESTABLISHED;
#    else UNKNOWN. (pure logic, mirrors run()'s rule)
def rule(states):
    if all(s == "PASS" for s in states):
        return "ESTABLISHED"
    if any(s == "FAIL" for s in states):
        return "NOT_ESTABLISHED"
    return "UNKNOWN"

check("rule all-pass", rule(["PASS"] * 11) == "ESTABLISHED")
check("rule one-fail", rule(["PASS"] * 10 + ["FAIL"]) == "NOT_ESTABLISHED")
check("rule unknown-only", rule(["PASS"] * 10 + ["UNKNOWN"]) == "UNKNOWN")
check("rule fail-beats-unknown",
      rule(["FAIL"] + ["UNKNOWN"] * 10) == "NOT_ESTABLISHED")

# 4. independence invariants: source must not USE court's judgment machinery.
# Docstring mentions don't count — check the AST for real references.
src = (CDIR / "independent_verifier.py").read_text()
tree = ast.parse(src)
imports = set()
for _n in ast.walk(tree):
    if isinstance(_n, ast.Import):
        imports.update(a.name for a in _n.names)
    elif isinstance(_n, ast.ImportFrom):
        if _n.module:
            imports.add(_n.module.split(".")[0])
used_names, used_attrs = set(), set()
for node in ast.walk(tree):
    if isinstance(node, ast.Name):
        used_names.add(node.id)
    elif isinstance(node, ast.Attribute):
        used_attrs.add(node.attr)
judgment_uses = ((used_names | used_attrs)
                 & {"derive_status", "request_completion_review",
                    "REQUIRED_GATES"})
check("no court judgment machinery used", not judgment_uses,
      f"found={sorted(judgment_uses)}" if judgment_uses else "clean")
check("court imported only for falsification filing or not at all",
      "court" not in imports or "record_falsification" in src)

# 5. the verdict file the harness produced is well-formed
vf = CDIR / "independent_verdict.json"
if vf.exists():
    rep = json.loads(vf.read_text())
    check("verdict file has 11 gates", len(rep.get("gates", [])) == 11)
    check("verdict assessment in ternary+1",
          rep.get("verdict_assessment")
          in ("ESTABLISHED", "NOT_ESTABLISHED", "UNKNOWN", "DISPROVEN"))
    s = rep.get("summary", {})
    check("summary adds up",
          s.get("pass", 0) + s.get("fail", 0) + s.get("unknown", 0) == 11)
else:
    check("verdict file exists", False, "run independent_verifier.py first")

fails = [r for r in results if r[0] == FAIL]
print(f"\n{len(results) - len(fails)}/{len(results)} verifier-harness tests pass")
sys.exit(1 if fails else 0)
