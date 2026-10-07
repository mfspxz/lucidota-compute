"""
Medium-findings regression tests — war-001-mediums.
RT-C3 (honest provenance), RT-C13 (unknown reliability), RT-C16 (task_id).
Run: python3 mediums_tests.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

CDIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CDIR))
sys.path.insert(0, str(CDIR / "adapters"))

import nvidia as nv_ad
import router
from contracts import TaskFeatures

PASS, FAIL = "PASS", "FAIL"
results = []


def check(name, cond, detail=""):
    results.append((PASS if cond else FAIL, name, detail))
    print(f"[{results[-1][0]}] {name} — {detail}")


# --- RT-C3: provenance derived from measurement metadata, evidence resolved.
m_super = {"phase1_sizes": {
    f"s{i}": {"http": 200, "sentinel_hit_32tok": i < 3} for i in range(6)}}
prov = nv_ad._provenance_for("nvidia/nemotron-3-super-120b-a12b", m_super)
check("C3 confidence derived, not hardcoded",
      prov.confidence != 0.97 and prov.confidence == round(min(0.95, 0.40 + 0.05 * 6 + 0.05 * 3), 2),
      f"confidence={prov.confidence}")
check("C3 evidence_ref resolves to real files",
      all(Path(p).exists() for p in prov.evidence_ref.split("+")),
      prov.evidence_ref[:60])
check("C3 verified_by stamped",
      prov.verified_by == "adapters.nvidia:_provenance_for", prov.verified_by)

# Missing evidence -> UNVERIFIED, confidence 0.0.
orig = nv_ad.EVIDENCE_FILES
nv_ad.EVIDENCE_FILES = [Path("/nonexistent/probe.json")]
try:
    bad = nv_ad._provenance_for("x", m_super)
finally:
    nv_ad.EVIDENCE_FILES = orig
check("C3 missing evidence -> UNVERIFIED",
      bad.confidence == 0.0 and bad.evidence_ref.startswith("MISSING"),
      bad.evidence_ref[:40])

# describe() end-to-end: real caps carry derived provenance.
src = nv_ad.describe()
caps = [c for c in src.capabilities.values()
        if c.name.startswith("input_capacity_tokens:")]
check("C3 describe() caps proven with derived confidence",
      all(c.status == "PROVEN" and c.provenance.confidence != 0.97
          and c.provenance.verified_by for c in caps),
      f"{len(caps)} caps, confidences={[c.provenance.confidence for c in caps]}")

# --- RT-C13: unknown reliability is UNKNOWN, capped and flagged.
known, rel = router._reliability("nvidia/nemotron-3-super-120b-a12b")
check("C13 measured reliability returned",
      known is True and rel == 1.0, f"({known}, {rel})")
unknown, urel = router._reliability("nvidia/no-such-model-zzz")
check("C13 unknown reliability is UNKNOWN, not 1.0",
      unknown is False and urel is None, f"({unknown}, {urel})")

# Unknown reliability caps effective quality and flags it.
orig_rel = router._reliability
router._reliability = lambda mid: (False, None)  # force unknown
try:
    sources = __import__("registry").load()
    nkey = [k for k in sources if k.startswith("nvidia/")][0]
    t = TaskFeatures(task_class="reasoning", input_size=1000,
                     extra={"purpose": "t", "value": 0.9})
    has_ev, eff, note = router._measured_quality_score(nkey, t, sources[nkey])
finally:
    router._reliability = orig_rel
# Real file: super reasoning quality is 1.0 (arithmetic) -> eff must be 0.7
check("C13 unmeasured reliability capped at 0.7 and flagged",
      has_ev and abs(eff - 0.7) < 1e-9 and "UNKNOWN" in note,
      f"eff={eff:.3f} note={note[:70]}")

# Measured reliability still discounts honestly (ultra: 0.933 * 0.588).
t2 = TaskFeatures(task_class="retrieval", input_size=1000,
                  extra={"purpose": "t", "value": 0.9})
has_ev2, eff2, note2 = router._measured_quality_score(nkey, t2, sources[nkey])
check("C13 measured reliability still applied",
      has_ev2 and eff2 < 0.933 and "UNKNOWN" not in note2,
      f"eff={eff2:.3f}")

# --- RT-C16: task_id uniqueness under burst.
import queue as Q
ids = [Q.add(objective=f"burst-{i}", extra={"purpose": "t"})["task_id"]
       for i in range(200)]
check("C16 200 burst adds, all ids unique", len(set(ids)) == 200,
      f"unique={len(set(ids))}")
check("C16 id format task-<12hex>",
      all(i.startswith("task-") and len(i) == 17 and
          all(c in "0123456789abcdef" for c in i[5:]) for i in ids),
      ids[0])
# Cleanup the burst rows so the queue stays clean.
recs = Q._load()
keep = [r for r in recs if r["task_id"] not in set(ids)]
Q._save(keep)

print()
n_pass = sum(1 for r, _, _ in results if r == PASS)
print(f"{n_pass}/{len(results)} mediums tests pass")
sys.exit(0 if n_pass == len(results) else 1)
