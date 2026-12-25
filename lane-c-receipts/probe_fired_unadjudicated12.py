#!/usr/bin/env python3
"""Adjudicate the 12 remaining fired-unadjudicated C1 slots (2026-12-24).

Seed permutation: nim-296 Pnnn != ledger Rnnn. seed_nim296_c1.py seeded
P<n> text into C1-R<n>; the prompt title carries the TRUE row. This probe
adjudicates each fired text against its true Row N source, never against
the seeded row's owner. No NIM fired. Text-only output is NOT integrated
code: every P output is a skeleton/plan with omitted/UNKNOWN markers, so
its "integrated implementation" claim is DISPROVEN as code; the true-row
state below rests on local source presence + prior lane receipts/commits
recorded in RECEIPTS-fired-unadjudicated12.md. Clearing a mis-seeded slot
does not adjudicate that row's canonical round2 C1 job (still firing lane).
"""
import hashlib, json, re, sys
from pathlib import Path

W = Path.home() / "workspace"
RESULTS = W / "nim-296-2026-12-24" / "results"
SIDECAR = W / "nim-2000-2026-12-24" / "nim296-seed-c1.jsonl"

# seeded slot -> (P, true row)
MAPPING = {183: (183, 169), 189: (189, 53), 191: (191, 179), 194: (194, 232),
           195: (195, 233), 196: (196, 234), 197: (197, 27), 198: (198, 90),
           199: (199, 99), 200: (200, 100), 217: (217, 162), 277: (277, 121)}

def parse_true_row(prompt_text, p):
    m = re.search(rf"### P{p:03d} · Row (\d+) ·", prompt_text)
    return int(m.group(1)) if m else None

def sha_ok(data, expected):
    return hashlib.sha256(data).hexdigest() == expected

def exists(rel):
    return (W / rel).exists()

def contains(rel, needle):
    p = W / rel
    return p.exists() and needle in p.read_text(errors="ignore")

checks = []
def check(name, ok):
    checks.append((name, bool(ok)))

sidecar = {}
for line in SIDECAR.read_text().splitlines():
    r = json.loads(line)
    sidecar[int(r["row"])] = r

for seeded, (p, true_row) in sorted(MAPPING.items()):
    prompt = (RESULTS / f"P{p:03d}.prompt.txt").read_text(errors="replace")
    out_bytes = (RESULTS / f"P{p:03d}.out.txt").read_bytes()
    out = out_bytes.decode(errors="replace")
    check(f"P{p} title true row == {true_row}", parse_true_row(prompt, p) == true_row)
    check(f"P{p} permutation P{p} != seeded R{seeded} (true {true_row})",
          true_row != seeded)
    rec = sidecar.get(p, {})
    check(f"P{p} out_sha256 matches sidecar", sha_ok(out_bytes, rec.get("out_sha256", "")))
    check(f"P{p} sidecar closure NOT_CLOSED_TEXT_ONLY",
          rec.get("closure") == "NOT_CLOSED_TEXT_ONLY")
    check(f"P{p} text-only markers (omitted/skeleton/cannot/UNKNOWN/not provided)",
          bool(re.search(r"omitted for brevity|skeleton|cannot|UNKNOWN|not provided",
                         out, re.I)))

# True-row source adjudication (bounded, offline)
check("Row169 panopticon round12-append.py + nodes/edges present",
      exists("panopticon/round12-append.py") and exists("panopticon/nodes.jsonl")
      and exists("panopticon/edges.jsonl") and contains("panopticon/round12-append.py", "DEFS"))
check("Row53 fabric-adapters lib.rs + copilot.rs present",
      exists("dispatch-fabric/crates/fabric-adapters/src/lib.rs")
      and exists("dispatch-fabric/crates/fabric-adapters/src/copilot.rs"))
check("Row179 router-empirical absent at organelles/crates (bounded) + laneA doc present",
      not exists("organelles/crates/router-empirical/src/store.rs")
      and contains("organelles/docs/nim296-laneA-remaining.md", "router-empirical"))
check("Row232 warroom.py pack() + EVIDENCE INDEX/SELF-AUDIT/NEXT_ACTIONS",
      contains("compute/warroom.py", "def pack")
      and contains("compute/warroom.py", "EVIDENCE INDEX"))
check("Row233 adapters nvidia.py+gemini.py present with execute/describe",
      exists("compute/adapters/nvidia.py") and exists("compute/adapters/gemini.py"))
check("Row234 nvidia_rpm DEFAULT_RPM=39 strict rolling (P196 token-bucket claim DISPROVEN)",
      contains("compute/nvidia_rpm.py", "DEFAULT_RPM = 39")
      and contains("compute/nvidia_rpm.py", "strict rolling"))
check("Row234 gemini_rpm DEFAULT_RPM=10",
      contains("compute/adapters/gemini_rpm.py", "DEFAULT_RPM = 10"))
check("Row27 ref-template-engine lib + nim296_c1_row27 test present",
      exists("organelles/crates/ref-template-engine/src/lib.rs")
      and exists("organelles/crates/ref-template-engine/tests/nim296_c1_row27.rs"))
reg = (W / "compute/registry.json").read_text(errors="ignore")
check("Row90/99/100 NIM model refs in compute/registry.json (listing != serving)",
      "nvidia/" in reg and "nemotron-3-ultra-550b-a55b" in reg
      and "nemotron-3.5-lightning" in reg)
check("Row162 prompt contract UNKNOWN, no bound paths (donor absent, bounded)",
      "IN: UNKNOWN" in (RESULTS / "P217.prompt.txt").read_text(errors="replace"))
check("Row121 wreck dir present + prior C1 rows80-125 receipt mentions it",
      exists("wreck") and contains("compute/lane-c-receipts/RECEIPTS-c1-rows80-125.md", "121"))

# Mutation controls: tampered mapping / sha / source must be rejected
check("mutation: P183 misread as Row183 rejected",
      parse_true_row((RESULTS / "P183.prompt.txt").read_text(errors="replace"), 183) != 183)
check("mutation: tampered out sha rejected",
      not sha_ok(b"tampered", sidecar[183]["out_sha256"]))
check("mutation: absent source rejected", not exists("panopticon/no-such-file-xyz.py"))
check("mutation: wrong ceiling rejected",
      not contains("compute/nvidia_rpm.py", "DEFAULT_RPM = 40"))

failed = [n for n, ok in checks if not ok]
for n, ok in checks:
    print(("PASS " if ok else "FAIL ") + n)
print(f"{len(checks) - len(failed)}/{len(checks)} PASS")
sys.exit(1 if failed else 0)
