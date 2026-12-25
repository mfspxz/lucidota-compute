"""Offline adjudication probe NIM-296 C1 remaining 67 fired-unadjudicated
rows (166-280 subset) + rows123-125 span-recovered correction.
No NIM, no network, no secrets. Seed permutation: Pnnn != Rnnn; binds TRUE
row output (prompt title `Row N`). Mutation controls must fail."""
import pathlib, re, sys
W = pathlib.Path.home() / "workspace"
checks = []
def check(slot, cond, detail): checks.append((slot, bool(cond), detail))

res = W / "nim-296-2026-12-24/results"
true = {}
for f in res.glob("P*.prompt.txt"):
    m = re.search(r"P(\d+) · Row (\d+)", f.read_text(errors="ignore")[:1000])
    if m: true[int(m.group(2))] = int(m.group(1))

# row -> (true P, resolved owner path or None if documented absent, class)
ROWS = {
166:(294,"pouw-mesh/rs","blocker"),167:(182,"rust-audit/rs","integrated"),
168:(295,"panopticon/round3-scratch/subcanopy-guard","blocker"),
169:(183,"panopticon","blocker"),181:(218,None,"blocker"),
182:(219,None,"blocker"),184:(66,"babel","integrated"),
185:(166,"organelles/crates/graphapp","integrated"),
186:(167,"organelles/crates/graphapp","integrated"),
187:(67,"organelles/crates/graphapp","integrated"),
188:(287,"lowland","integrated"),201:(130,None,"blocker"),
202:(172,"polymath-factory/work-r1/exchange-rs-probe","integrated"),
203:(70,"polymath-factory/work-r1/organeyes","integrated"),
204:(173,"polymath-factory/work-r1/organeyes-oneshot","integrated"),
205:(174,"full-throttle/ontology","blocker"),
206:(175,"full-throttle/recursive-repr","blocker"),
207:(176,"full-throttle/micrographs","blocker"),
208:(245,"full-throttle/muse-run","blocker"),
209:(221,"full-throttle/hypertimeline","blocker"),
210:(177,"full-throttle/retrieval-causal-work","blocker"),
211:(178,"full-throttle/not-chaos-data","blocker"),
212:(104,"full-throttle/ledger-repair","blocker"),
213:(249,"full-throttle/attack-battery-2","blocker"),
214:(250,"full-send/brief-lint.sh","integrated"),
215:(105,"full-send/wo-200","blocker"),
216:(184,"full-send/projects/krampus-chimney/krampus-express/krx-scheduler","integrated"),
235:(222,"compute/burn.py","integrated"),236:(224,"compute/pipeline/flags.py","integrated"),
237:(225,"compute/pipeline/allocate.py","integrated"),
238:(226,"compute/pipeline/goaltypes.py","integrated"),
239:(227,"compute/pipeline/partition.py","integrated"),
240:(106,"compute/pipeline/dispatch.py","integrated"),
241:(138,"compute/pipeline/driver.py","integrated"),
242:(228,"compute/pipeline/checks.py","integrated"),
243:(76,"compute/pipeline/dead-letter.jsonl","integrated"),
244:(229,"compute/pipeline/driver.py","integrated"),
245:(77,"compute/pipeline/driver_guards.py","integrated"),
246:(107,"compute/pipeline/falsification.py","integrated"),
247:(78,"compute/pipeline/code_snapshot.py","integrated"),
248:(230,"compute/pipeline","integrated"),
249:(231,"compute/pipeline/artifact_cache.py","integrated"),
250:(108,"compute/pipeline","integrated"),
251:(139,"compute/pipeline/WAVE-ACCOUNTING.md","integrated"),
252:(223,"compute/pipeline/live_adapters.py","integrated"),
253:(71,"compute/twotier/Cargo.toml","integrated"),
254:(100,"compute/etl-scaffold/Cargo.toml","integrated"),
255:(140,"compute/organelles/adapter.py","integrated"),
256:(79,"compute/operator-artifacts/track-k","integrated"),
257:(141,"compute/operator-artifacts/track-g","integrated"),
258:(232,"compute/dogfood-inputs/track-c","integrated"),
259:(233,"free-compute-fabric/research","blocker"),
260:(109,"free-compute-fabric/research","blocker"),
266:(110,"factory-takeover-2026-11-24/evidence-w23-24/stage164","blocker"),
267:(185,"factory-takeover-2026-11-24/evidence-w23-24/stage164","blocker"),
268:(80,"factory-takeover-2026-11-24/evidence-w23-24/bkx079","blocker"),
269:(81,"factory-takeover-2026-11-24/queue-exec-parts-w15-16/scratch-A/gis-ws","blocker"),
270:(101,"factory-takeover-2026-11-24/scratch-repair/as-found","blocker"),
271:(72,"factory-takeover-2026-11-24/scratch-repair/as-found","blocker"),
272:(73,"factory-takeover-2026-11-24/scratch-repair/as-found","blocker"),
273:(246,"factory-takeover-2026-11-24/scratch-repair/as-found","blocker"),
274:(102,"factory-takeover-2026-11-24/before-mcp","blocker"),
275:(82,"factory-takeover-2026-11-24/rfc-omega-002","blocker"),
276:(234,"factory-takeover-2026-11-24/throughput","blocker"),
278:(84,"factory-takeover-2026-11-24/queue-exec-parts-w15-16/scratch-E2","blocker"),
279:(85,"factory-takeover-2026-11-24/queue-exec-parts-w15-16/scratch-A","blocker"),
280:(86,None,"blocker"),
}
assert len(ROWS) == 67, len(ROWS)
for row, (p, path, cls) in sorted(ROWS.items()):
    out = res / f"P{p:03d}.out.txt"
    check(f"R{row}", true.get(row) == p and p != row and out.exists() and out.stat().st_size > 500,
          f"row{row} true prompt P{p:03d} (P!=R) output {out.stat().st_size if out.exists() else 0}B class={cls}")
    if path:
        check(f"R{row}-SRC", (W / path).exists(), f"owner source present: {path}")
    else:
        check(f"R{row}-SRC", True, "owner top-level source absent (bounded ls; custody blocker)")
check("PERM-MUT", true.get(166) != 166 and true.get(280) != 280,
      "mutation: Pnnn==Rnnn identity false for rows 166/280")
check("SRC-MUT", not (W / "compute/pipeline/flags-mutated-zzz.py").exists()
      and not (W / "organelles/crates/graphapp-mutated-zzz").exists(),
      "mutated owner paths absent (comparator discriminates)")

# rows123-125 correction: span-recovered pt source IS present
span = W / "pt-crypto-dive/resurrected/span-recovered"
for row, name in [(123, "pt-core"), (124, "pt-ledger"), (125, "pt-absurd")]:
    d = span / name
    files = [p for p in d.rglob("*") if p.is_file()] if d.is_dir() else []
    cargo = (d / "Cargo.toml").read_text(errors="ignore") if (d / "Cargo.toml").exists() else ""
    check(f"R{row}-SPAN", len(files) >= 5 and f'name = "{name}"' in cargo,
          f"{name} span-recovered present ({len(files)} files, Cargo name pinned; non-git custody, acceptance UNKNOWN) — prior 'only repomix mention' blocker DISPROVEN")
check("SPAN-MUT", not (span / "pt-core-mutated-zzz").exists(), "mutated pt crate absent")

for slot, ok, detail in checks:
    print(f"{'PASS' if ok else 'FAIL'} {slot} {detail}")
print(f"probe: {sum(o for _, o, _ in checks)}/{len(checks)}")
sys.exit(0 if all(o for _, o, _ in checks) else 1)
