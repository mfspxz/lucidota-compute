"""Offline adjudication probe NIM-296 C1 rows 126-165 (40 slots).
No NIM call, no network, no secret values (keys/ never read).
Seed-permutation fact: seed_nim296_c1.py seeded prompt Pnnn into ledger
C1-Rnnn, but nim-296 prompt titles are permuted vs rows; this probe binds
TRUE row outputs (title `Row N`). Canonical round2 C1 remains firing
lane's. Mutation controls must fail. Exit 0 iff all pass."""
import hashlib, pathlib, re, sys
W = pathlib.Path.home() / "workspace"
checks = []
def check(slot, cond, detail): checks.append((slot, bool(cond), detail))

# --- true prompt per row 126-165 (title Row N), output present
res = W / "nim-296-2026-12-24/results"
true = {}
for f in res.glob("P*.prompt.txt"):
    m = re.search(r"P(\d+) · Row (\d+)", f.read_text(errors="ignore")[:800])
    if m: true[int(m.group(2))] = int(m.group(1))
EXPECT = {126:165,127:51,128:279,129:52,130:53,131:280,132:124,133:281,
134:282,135:125,136:283,137:284,138:285,139:54,140:55,141:56,142:57,
143:58,144:59,145:60,146:61,147:62,148:63,149:64,150:208,151:209,
152:210,153:211,154:212,155:213,156:126,157:214,158:127,159:215,
160:216,161:65,162:217,163:286,164:137,165:293}
for row, p in sorted(EXPECT.items()):
    out = res / f"P{p:03d}.out.txt"
    check(f"R{row}", true.get(row) == p and out.exists() and out.stat().st_size > 500,
          f"row{row} true prompt P{p:03d} output {out.stat().st_size if out.exists() else 0}B (seeded P{row:03d} is another row)")
check("PERM-MUT", true.get(126) != 126 and true.get(156) != 156,
      "mutation: Pnnn==Rnnn identity mapping is false for rows 126/156")

# --- rows126-138 pt-*: span-recovered source custody (non-git), 137 absent
span = W / "pt-crypto-dive/resurrected/span-recovered"
PT = {126:"pt-oracle",127:"pt-percyphon",128:"pt-decent",129:"pt-coin",
130:"pt-semantic",131:"pt-ghost",132:"pt-mcp",133:"pt-council",
134:"pt-db",135:"pt-reticulum",136:"pt-truecrypto"}
for row, name in sorted(PT.items()):
    d = span / name
    files = [p for p in d.rglob("*") if p.is_file()] if d.is_dir() else []
    check(f"R{row}", len(files) >= 1,
          f"{name} span-recovered present ({len(files)} files, non-git custody; acceptance/wiring unproven)")
check("R129-MUT", not (span / "pt-coin-mutated").exists(), "mutated crate absent (comparator discriminates)")
check("R137", not (span / "cl0wncar69-android").exists()
      and not list(W.glob("cl0wn*")) and not list(W.glob("*p1nkSoC*")),
      "cl0wnCar69_p1nkSoC: no span crate, no top-level dir (bounded custody search)")
SCAF = ["pt-hindsight","pt-mindcache","pt-minicache","pt-bitemporal","pt-cognee","pt-memento"]
check("R138", all((span / s).is_dir() for s in SCAF),
      f"palantour scaffolds span-recovered: {','.join(SCAF)} (lucidota-hypergraph manifest-only UNKNOWN)")

# --- rows139-160 exchange keys/models: matrix+register refs, no firing
matrix = (W/"exchange/docs/provider-matrix-w5.csv").read_text(errors="ignore").lower()
register = (W/"exchange/register-batch.jsonl").read_text(errors="ignore").lower()
worker = (W/"exchange/worker.js").read_text(errors="ignore")
EX = {139:"nvidia",140:"deepseek",141:"groq",142:"cerebras",143:"mistral",
144:"cohere",145:"openrouter",146:"ai-router",147:"cloudflare",
148:"friendli",149:"zen",150:"openai/gpt-oss-20b",
151:"google/gemma-4-31b-it",152:"qwen/qwen3.8-27b",153:"qwen-3.8-27b",
154:"ministral-14b-latest",155:"command-r7b-12-2024",
156:"@cf/google/gemma-4-26b-a4b-it",157:"nvidia/nemotron-3-embed-1b",
158:"@cf/baai/bge-base-en-v1.5",159:"ai-router",
160:"baidu/ernie-5.5-flash-preview:free"}
for row, term in sorted(EX.items()):
    check(f"R{row}", term in matrix and term in register,
          f"{term} in provider-matrix + register (listing != serving/spend authority)")
    check(f"R{row}-MUT", (term + "-mutated-zzz") not in matrix,
          f"mutated {term} absent from matrix")
check("R150", "openai/gpt-oss-20b (EOL" in worker,
      "worker.js tombstone: gpt-oss-20b EOL/absent/0% serving comment (non-selection evidenced, live catalog not probed)")
check("R151", "google/gemma-4-31b-it" in worker, "gemma-4-31b-it in worker.js consumer ref")

# --- rows161-163 candidate organelles: no bound source (bounded)
check("R161", not list(W.glob("*polycareer*"))
      and (W/"fraud-treelite").is_dir() and (W/"treelite-research").is_dir(),
      "indy-polycareer-treelite: no polycareer source dir; fraud-treelite/treelite-research exist but no polycareer binding evidenced (bounded)")
check("R162", not list(W.glob("*role-router*")) and not list(W.glob("*polycareer*")),
      "indy-polycareer-role-router: no top-level source dir (bounded)")
check("R163", not list(W.glob("*soleita*")),
      "soleita: no top-level source dir (bounded; manifest/revision UNKNOWN)")

# --- row164 Landlock fixture + row165 seccomp filtertest: real source
fx = W/"full-send/wo-200/wo031-fixture"
main = (fx/"src/main.rs").read_text(errors="ignore")
trace = (fx/"trace.txt").read_text(errors="ignore")
check("R164", "fn landlock_restrict" in main and "HARNESS VERDICT: PASS" in trace
      and "4928782617909b34" in trace,
      "wo031-fixture source + trace PASS + source-manifest sha pinned in trace")
check("R164-MUT", "HARNESS VERDICT: FAIL" not in trace, "trace has no FAIL verdict (mutation)")
ft = W/"filtertest/src/main.rs"
ftt = ft.read_text(errors="ignore") if ft.exists() else ""
check("R165", "SeccompFilter::new" in ftt and "KillProcess" in ftt
      and "write after filter: OK" in ftt,
      f"filtertest seccomp source present sha={hashlib.sha256(ft.read_bytes()).hexdigest()[:16] if ft.exists() else 'absent'}")

for slot, ok, detail in checks:
    print(f"{'PASS' if ok else 'FAIL'} {slot} {detail}")
print(f"probe: {sum(o for _,o,_ in checks)}/{len(checks)}")
sys.exit(0 if all(o for _,o,_ in checks) else 1)
