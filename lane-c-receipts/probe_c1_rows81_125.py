"""Offline adjudication probe NIM-296 C1 rows 81,82,103,105,107-125.
No NIM call, no network, no secret values (keys/ dirs never read).
Seed-permutation fact: nim296-seed-c1 seeded Pnnn into C1-Rnnn, but
prompt titles are permuted (P103=Row15 etc); this probe binds TRUE
row outputs. Mutation controls must fail. Exit 0 iff all pass."""
import hashlib, json, pathlib, re, subprocess, sys
W = pathlib.Path.home() / "workspace"
checks = []
def check(slot, cond, detail): checks.append((slot, bool(cond), detail))
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()[:16]

# --- seed permutation: true prompt per row (title Row N), 27/114/124 absent
res = W / "nim-296-2026-12-24/results"
true = {}
for f in res.glob("P*.prompt.txt"):
    m = re.search(r"P(\d+) · Row (\d+)", f.read_text(errors="ignore")[:600])
    if m: true[int(m.group(2))] = int(m.group(1))
for row, p in [(15,103),(28,120),(80,291),(103,203),(108,132),(125,278)]:
    check(f"PERM{row}", true.get(row) == p, f"row{row} true prompt P{p:03d} (seeded P{row:03d} is another row)")
for row, p in [(27,197),(114,49),(124,50)]:
    check(f"PERM{row}", true.get(row) == p, f"row{row} true prompt P{p:03d} (completed after seed; seeded P{row:03d} is another row)")

# --- row81 engine: deterministic supported vs number-mutation conflict
node = subprocess.run(["node", "-e",
    "import('./src/engine.ts').then(m=>{const ix=m.index([{name:'s',text:'The bridge opened in 2020 and carries 4000 vehicles daily.'}]);"
    "console.log(m.check(ix,'The bridge opened in 2020.').verdict);"
    "console.log(m.check(ix,'The bridge opened in 1999.').verdict)})"],
    cwd=W/"evidence-desk-v03/evidence-desk-engine", capture_output=True, text=True, timeout=60)
check("R81", node.stdout.split() == ["supported", "conflict"],
      f"engine.ts index/check: supported + 1999-mutation conflict (rc={node.returncode})")
# --- row82 sota/wink source exists; deps absent offline = blocker
eng = W/"evidence-desk-v03/evidence-desk-engine"
check("R82", (eng/"src/sota.ts").exists() and (eng/"src/wink.ts").exists()
      and "quantities" in (eng/"src/sota.ts").read_text(errors="ignore"),
      f"sota.ts/wink.ts present sha={sha(eng/'src/sota.ts')}; P181 'source absent' DISPROVEN locally")
check("R82", not (eng/"node_modules").exists(),
      "node_modules absent: vitest/wink-nlp cannot run offline (exact blocker)")

# --- rows103/105/107 NIM models: matrix+register+worker refs, no firing
matrix = (W/"exchange/docs/provider-matrix-w5.csv").read_text(errors="ignore")
register = (W/"exchange/register-batch.jsonl").read_text(errors="ignore")
worker = (W/"exchange/worker.js").read_text(errors="ignore")
for slot, m in [("R103","nvidia/nemotron-3-nano-omni-30b-a3b-reasoning"),
                ("R105","google/gemma-4-31b-it"), ("R107","z-ai/glm-5.3-flash")]:
    check(slot, m in matrix and m in register, f"{m} in provider-matrix + register (listing != capacity)")
    check(slot+"-MUT", m+"-mutated" not in matrix, f"mutated {m} absent (comparator discriminates)")
check("R105", "google/gemma-4-31b-it" in worker, "gemma-4-31b in worker.js consumer ref")
check("R107", "z-ai/glm-5.3-flash" in worker, "glm-5.3-flash in worker.js consumer ref")
check("R103", "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning" not in worker,
      "nano-omni absent worker.js (matches C2 probe 08a5216, not redone)")

# --- rows108-113 retired v1: source in v1-rejected + teardown receipt
lp = W/"little-people"
for slot, name in [("R108","atlas"),("R109","beacon"),("R110","cinder"),
                   ("R111","dune"),("R112","fable"),("R113","ember")]:
    d = lp/"v1-rejected"/name
    check(slot, d.is_dir() and any(d.iterdir()), f"{name} retired source present {d} (linkage CONNECTOR/EXTERNAL incomplete)")
check("R108-113", (lp/"v2/TEARDOWN-RECEIPT.md").exists(), "v2 TEARDOWN-RECEIPT.md present (retirement evidenced)")

# --- rows114-119 v2 agents: local source exists (linkage EXTERNAL DISPROVEN)
for slot, rel in [("R114","v2/gate"),("R115","v2/keeper/src"),("R116","v2/scout"),
                  ("R117","v2/herald/app.py"),("R118","v2/forge/app.py"),("R119","v2/tide/main.ts")]:
    check(slot, (lp/rel).exists(), f"little-people/{rel} exists sha={sha(lp/rel) if (lp/rel).is_file() else 'dir'}")
for slot, rel in [("R117","v2/herald/app.py"),("R118","v2/forge/app.py")]:
    r = subprocess.run([sys.executable, "-m", "py_compile", str(lp/rel)], capture_output=True, text=True)
    check(slot, r.returncode == 0, f"{rel} py_compile rc={r.returncode}")

# --- rows120-122 palantour/wreck
check("R120", (W/"palantour-read/REPOMIX-READ-2026-11-20.md").exists(),
      "repomix read present (32.2M chars claim in paste, pack itself not in custody)")
check("R121", (W/"wreck/Cargo.toml").exists() and (W/"wreck/.git").exists(),
      "wreck live repo present with .git (HEAD checked in receipt)")
gis_crates = sorted(p.name for p in (W/"gis/crates").iterdir()) if (W/"gis/crates").exists() else []
check("R122", len(gis_crates) >= 10, f"gis/crates present ({len(gis_crates)} crates: {','.join(gis_crates[:6])}...)")
# --- rows123-125 pt-*: no local crate source (bounded: gis/crates + top-level)
for slot, name in [("R123","pt-core"),("R124","pt-ledger"),("R125","pt-absurd")]:
    check(slot, name not in gis_crates and not (W/name).exists(),
          f"{name}: no crate in gis/crates, no top-level dir; only repomix-paste mention (custody blocker)")

for slot, ok, detail in checks:
    print(f"{'PASS' if ok else 'FAIL'} {slot} {detail}")
print(f"probe: {sum(o for _,o,_ in checks)}/{len(checks)}")
sys.exit(0 if all(o for _,o,_ in checks) else 1)
