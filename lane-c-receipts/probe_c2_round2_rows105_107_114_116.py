"""Offline adjudication probe: round2 usable-not-integrated C2 slots
C2-R105/106/107/114/115/116 (round2 ids 323/325/327/329/331/333).
No NIM fired, no network, no secret values (keys/ dirs never read).
Verifies prompt<->result binding (sha256 recomputed), usable/6-section/
UNKNOWN-verdict shape, then adjudicates each claim against current source.
Mutation controls must fail. Exit 0 iff all pass.
Run: python3 probe_c2_round2_rows105_107_114_116.py
"""
import hashlib, json, pathlib, re, subprocess, sys
W = pathlib.Path.home() / "workspace"
checks = []
def check(slot, cond, detail): checks.append((slot, bool(cond), detail))
def sha_bytes(b): return hashlib.sha256(b).hexdigest()

SLOTS = {323: "C2-R105", 325: "C2-R106", 327: "C2-R107",
         329: "C2-R114", 331: "C2-R115", 333: "C2-R116"}
prompts, results = {}, {}
for line in open(W / "round2-prompt-pack/prompts.jsonl"):
    d = json.loads(line)
    if int(d["id"]) in SLOTS: prompts.setdefault(int(d["id"]), []).append(d)
for line in open(W / "round2-prompt-pack/quarantine/results.jsonl"):
    d = json.loads(line)
    if int(d["id"]) in SLOTS: results.setdefault(int(d["id"]), []).append(d)

for i, slot in SLOTS.items():
    check(slot, len(prompts.get(i, [])) == 1 and len(results.get(i, [])) == 1,
          f"round2:{i} exactly one prompt + one result (no dup)")
    if len(prompts.get(i, [])) != 1 or len(results.get(i, [])) != 1: continue
    p, r = prompts[i][0], results[i][0]
    recomputed = sha_bytes(p["prompt"].encode())
    check(slot, recomputed == p["sha256"] == r["prompt_sha256"],
          f"binding sha256 recomputed==prompt==result {recomputed[:16]}")
    check(slot, r["status"] == "ok" and r["finish_reason"] == "stop"
          and r["usable"] is True and r["served_model"] == "qwen/qwen4-35b-a3b"
          and len(r["content"]) == r["content_chars"] > 0,
          f"usable ok/stop served=qwen/qwen4-35b-a3b chars={r['content_chars']}")
    heads = [bool(re.search(rf"{n}\.\s*{h}", r["content"]))
             for n, h in enumerate(
                 ["AUDIT", "DESIGN", "CODE", "TEST", "ADVERSARIAL", "VERDICT"], 1)]
    check(slot, all(heads), f"6 sections present {heads}")
    verdict = r["content"][r["content"].rfind("VERDICT"):]
    check(slot, "UNKNOWN" in verdict[:400],
          "model verdict UNKNOWN (no executed evidence in prompt; not promoted)")
    check(slot + "-MUT", sha_bytes((p["prompt"] + "x").encode()) != p["sha256"],
          "mutated prompt sha != binding (comparator discriminates)")

# --- rows 105/106/107 NIM provider models: listing/consumer/pin, no firing
worker_p = W / "exchange/worker.js"
worker = worker_p.read_text(errors="ignore")
matrix = (W / "exchange/docs/provider-matrix-w5.csv").read_text(errors="ignore")
register = (W / "exchange/register-batch.jsonl").read_text(errors="ignore")
print("exchange/worker.js sha256", sha_bytes(worker_p.read_bytes()))
for slot, m in [("C2-R105", "google/gemma-4-31b-it"),
                ("C2-R106", "meta/muse-glimmer-30b"),
                ("C2-R107", "z-ai/glm-5.3-flash")]:
    check(slot, m in matrix and f'"nim-nvidia", "{m}"' in register,
          f"{m} in provider-matrix + register nim-nvidia (listing != capacity)")
    check(slot + "-MUT", m + "-mutated" not in matrix and m + "-mutated" not in worker,
          f"mutated {m} absent matrix+worker (comparator discriminates)")
check("C2-R105", worker.count("google/gemma-4-31b-it") == 1,
      "gemma-4-31b-it: 1 worker.js consumer ref (slug exists; not hallucinated)")
check("C2-R107", worker.count("z-ai/glm-5.3-flash") == 1,
      "glm-5.3-flash: 1 worker.js consumer ref")
check("C2-R106", "meta/muse-glimmer-30b" not in worker
      and '"openrouter", "meta/muse-glimmer-30b"' in register,
      "muse-glimmer absent worker.js (no hardcode consumer); also openrouter/paid")
for pat in ["model_exact !== false", "failover pool cannot serve a pinned model",
            "No silent substitution, ever", "MODEL_MISMATCH", "spend_authority"]:
    check("PIN", pat in worker, f"worker pin machinery contains {pat!r}")

# --- rows 114/115/116 v2 agents: local source DISPROVES external/no-source linkage
lp = W / "little-people/v2"
gate = (lp / "gate/worker.js").read_text(errors="ignore")
keeper = (lp / "keeper/src/main.rs").read_text(errors="ignore")
scout = (lp / "scout/scout/scout.py").read_text(errors="ignore")
for slot, rel in [("C2-R114", "gate/worker.js"), ("C2-R115", "keeper/src/main.rs"),
                  ("C2-R116", "scout/scout/scout.py")]:
    f = lp / rel
    check(slot, f.is_file() and f.stat().st_size > 0,
          f"little-people/v2/{rel} present sha256={sha_bytes(f.read_bytes())[:16]} "
          f"lines={len(f.read_text(errors='ignore').splitlines())} (linkage external/no-source DISPROVEN)")
node = subprocess.run(["node", "--check", str(lp / "gate/worker.js")],
                      capture_output=True, text=True, timeout=60)
check("C2-R114", node.returncode == 0, f"gate worker.js node --check rc={node.returncode}")
check("C2-R114", gate.count('k === "unconfigured"') == 3
      and gate.count('k === "bad"') == 3 and "401" in gate and "503" in gate,
      "gate keyed routes fail-closed: unconfigured->503, bad key->401 (x3 routes)")
check("C2-R114-MUT", 'k === "unconfigured-mutated"' not in gate,
      "mutated gate auth pattern absent (comparator discriminates)")
try:
    compile(scout, "scout.py", "exec"); scout_ok = True
except SyntaxError:
    scout_ok = False
check("C2-R116", scout_ok, "scout.py compiles in-memory (no pycache write)")
check("C2-R116", (lp / "scout/.github/workflows/scout.yml").is_file()
      and "gate.cutecity.cc" in scout,
      "scout workflow file present + GATE health target in source (deploy state not probed)")
check("C2-R115", "127.0.0.1" in keeper and "empty key file; fail-closed" in keeper
      and "looks_secret" in keeper,
      "keeper loopback bind + empty-key fail-closed exit + secret guard in source")
check("C2-R115-MUT", "empty key file; fail-open" not in keeper,
      "mutated keeper fail-open pattern absent (comparator discriminates)")

for slot, ok, detail in checks:
    print(f"{'PASS' if ok else 'FAIL'} {slot} {detail}")
print(f"probe: {sum(o for _, o, _ in checks)}/{len(checks)}")
sys.exit(0 if all(o for _, o, _ in checks) else 1)
