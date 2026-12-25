"""Lane C offline probe: custody DISPROVEN rows + connector/model consumer refs.
No NIM call, no network, no secret values. Exit 0 iff every check matches
the adjudicated claim it binds. Run: python3 probe_custody_connectors.py
"""
import pathlib, sys
W = pathlib.Path.home() / "workspace"
checks = []
def check(slot, cond, detail):
    checks.append((slot, bool(cond), detail))

rec = W / "aggravated-98-wave2/louisiana-recovered/src/crates"
rs = "\n".join(p.read_text(errors="ignore") for p in rec.rglob("*.rs"))
# Rows 89/176/177 custody DISPROVEN (bounded: recovered Louisiana crates)
for slot, pats in [("R089", ["WorkflowExecutor", "workflow_executor"]),
                   ("R176", ["strategy_registry", "StrategyRegistry"]),
                   ("R177", ["inference_metrics_and_budget_gate", "budget_gate"])]:
    check(slot, all(p not in rs for p in pats),
          f"{pats} absent from recovered crates ({len(rs)} bytes searched)")
# Rows 87/88/175/178/180/190/287 source presence (tests run separately)
for slot, rel, sym in [
    ("R087", "luci2ota-core/src/gate.rs", "SealedReceipt"),
    ("R088", "luci2ota-core/src/identity.rs", "KeyRegistry"),
    ("R175", "luci2ota-runtime/src/router.rs", "System1Engine"),
    ("R178", "luci2ota-runtime/src/memory_adapters.rs", "InMemoryCas"),
    ("R180", "luci2ota-runtime/src/gate_store.rs", "commit_completion"),
    ("R190", "luci2ota-bin/src/main.rs", "fn main"),
    ("R287", "luci2ota-bin/src/main.rs", "Cli")]:
    p = rec / rel
    check(slot, p.exists() and sym in p.read_text(errors="ignore"),
          f"{rel} contains {sym}")
# Rows 90/99-102 NVIDIA model consumer refs (serving probe = NIM call, forbidden)
worker = (W / "exchange/worker.js").read_text(errors="ignore")
for slot, model in [("R099", "nemotron-3-ultra-550b-a55b"),
                    ("R100", "nemotron-3.5-lightning-30b-a3b"),
                    ("R101", "nemotron-3.5-bolt-e4b"),
                    ("R102", "laguna-xs-2.1")]:
    check(slot, model in worker, f"{model} referenced in exchange/worker.js")
cli = W / "custom-connectors/custom.legacy-nvidia-nim/bin/nvidia-nim"
check("R090", cli.exists(), "nvidia-nim connector CLI present (not invoked: no NIM)")
# Rows 91/92 system connector custody existence
for slot, path in [("R091", "/opt/hatch/connectors/github/CONNECTOR.md"),
                   ("R092", "/opt/hatch/connectors/google_drive/CONNECTOR.md")]:
    check(slot, pathlib.Path(path).exists(), f"{path} present")
for slot, ok, detail in checks:
    print(f"{'PASS' if ok else 'FAIL'} {slot} {detail}")
print(f"probe: {sum(o for _, o, _ in checks)}/{len(checks)}")
sys.exit(0 if all(o for _, o, _ in checks) else 1)
