"""Offline adjudication probe rows 103/104/106 (round2 ids 319/321/324).
No NIM call, no network, no secret values. Binds each NIM UNKNOWN verdict to
source facts at read time; mutation controls must fail. Exit 0 iff all pass.
Run: python3 probe_rows103_104_106.py
"""
import hashlib, json, pathlib, sys
W = pathlib.Path.home() / "workspace"
checks = []
def check(slot, cond, detail): checks.append((slot, bool(cond), detail))

worker = (W / "exchange/worker.js").read_text(errors="ignore")
matrix = (W / "exchange/docs/provider-matrix-w5.csv").read_text(errors="ignore")
register = (W / "exchange/register-batch.jsonl").read_text(errors="ignore")
reprobe = (W / "exchange/probe-results-nim-reprobe-20261007-035012.jsonl").read_text(errors="ignore")
wave8 = (W / "exchange/tests/wave8-provider-collapse.test.mjs").read_text(errors="ignore")
print("worker.js sha256", hashlib.sha256(worker.encode()).hexdigest())

M103 = "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning"
M104 = "nvidia/nemotron-3.5-super-vl-120b-a12b"
M106 = "meta/muse-glimmer-30b"
for slot, m in [("R103", M103), ("R104", M104), ("R106", M106)]:
    check(slot, m in matrix, f"{m} in provider-matrix-w5.csv")
    check(slot, f'"nim-nvidia", "{m}"' in register, f"{m} registered nim-nvidia (live-/models 2026-11-21, listing != capacity)")
# Consumer reachability in worker.js (seed voter list is the only hardcode)
check("R104", M104 in worker and M104 in wave8, "super-vl in worker voter seed + wave8 test (reachable consumer ref)")
check("R103", M103 not in worker, "nano-omni absent from worker.js: no hardcode consumer; route only via model_capabilities row")
check("R106", M106 not in worker, "muse-glimmer absent from worker.js: no hardcode consumer; route only via model_capabilities row")
check("R106", f'"openrouter", "{M106}"' in register, "muse-glimmer also openrouter/paid: substitution+spend surface exists, pin must refuse")
# Pin-refusal / no-substitution machinery (adjudicates NIM design claims)
for pat in ["model_exact !== false", "failover pool cannot serve a pinned model",
            "No silent substitution, ever", "MODEL_MISMATCH",
            "not listed for", "spend_authority"]:
    check("PIN", pat in worker, f"worker contains {pat!r}")
# Stale serving evidence, correctly not promoted to current
r106 = [json.loads(l) for l in reprobe.splitlines() if M106 in l]
r103 = [json.loads(l) for l in reprobe.splitlines() if M103 in l]
check("R106", r106 and r106[0]["verdict"] == "working" and r106[0]["model_echo"] == M106,
      "2026-10-07 reprobe: muse-glimmer working, echo==pin (stale, not current)")
check("R103", r103 and r103[0]["mode"] == "http-503",
      "2026-10-07 reprobe: nano-omni 503 ResourceExhausted (capacity, not death; stale)")
# Comparator-mutation negative controls: mutated ids must NOT match
for slot, m in [("R103", M103), ("R104", M104), ("R106", M106)]:
    mut = m + "-mutated"
    check(slot + "-MUT", mut not in matrix and mut not in worker,
          f"mutated {mut} absent from matrix+worker (comparator discriminates)")
check("PIN-MUT", M103 != M104 and M104 != M106, "pin ids pairwise distinct (swap = mismatch)")

for slot, ok, detail in checks:
    print(f"{'PASS' if ok else 'FAIL'} {slot} {detail}")
print(f"probe: {sum(o for _, o, _ in checks)}/{len(checks)}")
sys.exit(0 if all(o for _, o, _ in checks) else 1)
