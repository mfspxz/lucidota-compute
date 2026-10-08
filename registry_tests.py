"""
Registry tests — RT-C2: evidence-verified registration.

A measured value is only as good as its evidence_ref. Unresolvable
evidence -> declared, never measured. Run: python3 registry_tests.py
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

CDIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CDIR))
import registry as reg
from contracts import (Authority, Capability, ComputeSource, Provenance,
                       SourceIdentity, TaskFeatures)

PASS, FAIL = "PASS", "FAIL"
results = []


def check(name, cond, detail=""):
    results.append((PASS if cond else FAIL, name, detail))
    print(f"[{PASS if cond else FAIL}] {name}"
          + (f" — {detail}" if detail and not cond else ""))


def _src(caps: dict) -> ComputeSource:
    return ComputeSource(
        identity=SourceIdentity(source_id="test-src", provider_id="test",
                                adapter_id="test", version="v1"),
        capabilities=caps, authority=Authority(can_compute=True))


def _cap(measured, evidence_ref):
    return Capability(name="c", declared="d", measured=measured,
                      provenance=Provenance(source="empirical_probe",
                                            evidence_ref=evidence_ref),
                      status="PROVEN")


# Isolate: tests use a temp registry, never the live one.
_tmp = Path(tempfile.mkdtemp())
reg.REGISTRY_PATH = _tmp / "registry.json"
reg.REGISTRY_CHANGES = _tmp / "registry-changes.jsonl"

# 1 — file evidence resolves.
ef = _tmp / "evidence.txt"
ef.write_text("real evidence")
ok, paths = reg.resolve_evidence(str(ef))
check("file-ref resolves", ok and paths == [str(ef)], str(paths))

# 2 — compound '+' ref resolves when all parts resolve.
ef2 = _tmp / "part2.txt"
ef2.write_text("more")
ok, paths = reg.resolve_evidence(f"{ef}+{ef2.name}")
check("compound ref resolves", ok and len(paths) == 2, str(paths))

# 3 — exec id resolves iff success in executions.jsonl.
expath = _tmp / "execs.jsonl"
expath.write_text(json.dumps({"execution_id": "exec-abc", "status": "success"})
                  + "\n" + json.dumps({"execution_id": "exec-bad",
                                        "status": "error"}) + "\n")
reg.EXECUTIONS_PATH = expath
ok, _ = reg.resolve_evidence("exec-abc")
check("exec-success resolves", ok)
ok, _ = reg.resolve_evidence("exec-bad")
check("exec-error does not resolve", not ok)
ok, _ = reg.resolve_evidence("exec-nope")
check("exec-unknown does not resolve", not ok)

# 4 — bogus / empty / free-text refs do not resolve.
for bad in ("/nonexistent/x.json", "", "   ", "some free text here"):
    ok, _ = reg.resolve_evidence(bad)
    check(f"unresolvable: {bad[:20]!r}", not ok)

# 5 — register() demotes unresolvable measured to declared.
s = _src({"good": _cap(100, str(ef)), "bad": _cap(200, "/nonexistent/x")})
key = reg.register(s)
loaded = reg.load()[key]
check("resolvable stays measured", loaded.capabilities["good"].measured == 100)
check("unresolvable demoted", loaded.capabilities["bad"].measured is None)
check("declared preserved on demote",
      loaded.capabilities["bad"].declared == "d")
check("verified_by set on resolve",
      loaded.capabilities["good"].provenance.verified_by == "registry")
check("verified_by empty on demote",
      loaded.capabilities["bad"].provenance.verified_by == "")

# 6 — feasible() honors demotion: required_capabilities needs measured.
t = TaskFeatures(task_class="inference", input_size=10,
                 extra={"required_capabilities": ["bad"]})
ok_keys, no = reg.feasible(t, {key: loaded})
check("demoted cap infeasible for required_capabilities",
      key in no and "missing measured capability" in no[key], str(no))
t2 = TaskFeatures(task_class="inference", input_size=10,
                  extra={"required_capabilities": ["good"]})
ok_keys, no = reg.feasible(t2, {key: loaded})
check("verified cap feasible", key in ok_keys, str(no))

# 7 — verify_evidence report shape (on the pre-registration source,
# where both caps are still measured).
s2 = _src({"good": _cap(100, str(ef)), "bad": _cap(200, "/nonexistent/x")})
rep = reg.verify_evidence("k", {"k": s2})
check("report has both caps", set(rep) == {"good", "bad"}, str(set(rep)))
check("report marks resolved",
      rep["good"]["resolved"] is True and rep["bad"]["resolved"] is False)
check("demoted cap absent post-register",
      "bad" not in reg.verify_evidence(key))

# 8 — backward compat: old provenance dict without new fields loads.
old = {"identity": {"source_id": "o", "provider_id": "p", "adapter_id": "a",
                    "version": "v"},
       "capabilities": {"c": {"declared": 1, "measured": 2,
                              "provenance": {"source": "declared",
                                             "confidence": 1.0,
                                             "tested_at": "t",
                                             "environment": {},
                                             "evidence_ref": ""},
                              "status": "NOT_TESTED"}},
       "cost_dims": {}, "authority": {}, "reliability": {},
       "registered_at": ""}
reg.REGISTRY_PATH.write_text(json.dumps({"old@k": old}))
loaded_old = reg.load()["old@k"]
check("old format loads",
      loaded_old.capabilities["c"].provenance.verified_by == "")

# 9 — save() re-seals atomically: the trust anchor never goes stale on a
# legitimate write (the burn lane's flip path depends on "seal-safe via
# reg.save"). Uses the temp registry from the isolation block above.
import integrity as _integ

reg.save({key: loaded})
ok, detail = _integ.verify_seal(reg.REGISTRY_PATH)
check("seal verifies immediately after save()", ok, str(detail.get("reason")))
check("seal .sha256 artifact exists",
      reg.REGISTRY_PATH.with_name("registry.json.sha256").exists())
check("seal .seal.json artifact exists",
      reg.REGISTRY_PATH.with_name("registry.json.seal.json").exists())

# 10 — second save re-seals: no stale seal after consecutive writes.
s2 = _src({"good": _cap(100, str(ef))})
key2 = reg.register(s2)
ok, detail = _integ.verify_seal(reg.REGISTRY_PATH)
check("seal verifies after second save (register path)", ok,
      str(detail.get("reason")))

# 11 — the seal actually covers content: tamper -> verify fails.
p = reg.REGISTRY_PATH
raw = p.read_bytes()
p.write_bytes(raw + b" ")
ok, detail = _integ.verify_seal(p)
check("tampered registry fails seal verification", not ok,
      str(detail.get("reason")))
p.write_bytes(raw)  # restore
ok, _ = _integ.verify_seal(p)
check("seal verifies again after restore", ok)

# 12 — signatures unchanged.
import inspect
check("register signature", str(inspect.signature(reg.register)) == "(source: 'ComputeSource') -> 'str'")
check("load signature", str(inspect.signature(reg.load)) == "() -> 'dict[str, ComputeSource]'")

# Restore live paths.
reg.REGISTRY_PATH = CDIR / "registry.json"
reg.REGISTRY_CHANGES = CDIR / "registry-changes.jsonl"
reg.EXECUTIONS_PATH = CDIR / "executions.jsonl"

print()
n_pass = sum(1 for r, _, _ in results if r == PASS)
print(f"{n_pass}/{len(results)} registry tests pass")
sys.exit(0 if n_pass == len(results) else 1)
