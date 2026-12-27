#!/usr/bin/env python3
"""nim296 compute rows 233/234 wire/production-E2E (night lane N part1):
compute_host composition root over the real adapters (233:
describe/register_<name> for subprocess/nvidia/gemini/ai_router/
litebox, allowlisted local subprocess execute, litebox admission)
and the real RPM limiters (234: nvidia/gemini acquire/peek/
set_limit, fixed clock). argv `call` + stdin JSONL `serve`, equal
stable receipt, comparator mutation, receipted denials, SIGKILL
restart with durable registry/rate state. No provider call is made
(no NIM): network adapters are described/registered only, execution
is the local subprocess adapter. State is temp-isolated; the live
registry, live RPM buckets and proof-ledger repo are never touched.
Run: python3 compute_adapters_wire_e2e.py
"""
import json
import os
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

CDIR = Path(__file__).resolve().parent
TMP = Path(tempfile.mkdtemp(prefix="compute-adapters-wire-"))
KEY = TMP / "throwaway-key"
KEY.write_text("07" * 32)
ENV = {**os.environ, "PL_SIG_KEY": str(KEY)}
CHECKS = []


def check(name, cond, detail=""):
    CHECKS.append((name, bool(cond)))
    if not cond:
        raise AssertionError(f"{name}: {detail}")


def call(state, op, inp):
    p = subprocess.run(
        [sys.executable, str(CDIR / "compute_host.py"), "--state", str(state),
         "call", "--op", op, "--input", json.dumps(inp)],
        capture_output=True, text=True, env=ENV, timeout=120)
    return p.returncode, json.loads(p.stdout)


class Serve:
    def __init__(self, state):
        self.proc = subprocess.Popen(
            [sys.executable, str(CDIR / "compute_host.py"), "--state", str(state),
             "serve"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True, env=ENV)

    def ask(self, op, inp):
        self.proc.stdin.write(json.dumps({"op": op, "input": inp}) + "\n")
        self.proc.stdin.flush()
        return json.loads(self.proc.stdout.readline())

    def kill(self):
        self.proc.send_signal(signal.SIGKILL)
        self.proc.wait(timeout=10)


def main():
    a, b = TMP / "a", TMP / "b"
    serve = Serve(b)

    # Identical command sequence on fresh state, both transports:
    # equal receipt + equal output per step (stateful steps included,
    # mirrored in the same order on both instances).
    sequence = []
    for name in ("subprocess", "nvidia", "gemini", "ai_router", "litebox"):
        sequence.append((f"233 describe {name}", "adapter.describe",
                         {"adapter": name}, True))
    for name in ("subprocess", "nvidia", "gemini", "ai_router", "litebox"):
        sequence.append((f"233 register {name}", "adapter.register",
                         {"adapter": name}, True))
    sequence += [
        ("233 execute echo", "adapter.execute_subprocess",
         {"argv": ["echo", "lane-n-233"]}, True),
        ("233 litebox admitted", "adapter.litebox_admissible",
         {"task_class": "code_execution"}, True),
        # Row 234: fixed clock, limit 2, two acquires fill the window.
        ("234 nvidia set_limit", "rpm.set_limit",
         {"provider": "nvidia", "rpm": 2, "now": 1000}, True),
        ("234 nvidia acquire 1", "rpm.acquire",
         {"provider": "nvidia", "now": 1000}, True),
        ("234 nvidia acquire 2", "rpm.acquire",
         {"provider": "nvidia", "now": 1000}, True),
        ("234 nvidia peek full", "rpm.peek",
         {"provider": "nvidia", "now": 1000}, True),
        ("234 gemini set_limit", "rpm.set_limit",
         {"provider": "gemini", "rpm": 1, "now": 1000}, True),
        ("234 gemini acquire", "rpm.acquire",
         {"provider": "gemini", "now": 1000}, True),
        # Receipted denials, identical on both transports.
        ("234 nvidia over-limit denial", "rpm.acquire",
         {"provider": "nvidia", "now": 1000}, False),
        ("234 gemini over-limit denial", "rpm.acquire",
         {"provider": "gemini", "now": 1000}, False),
        ("233 unknown adapter denial", "adapter.describe",
         {"adapter": "nope"}, False),
        ("233 non-allowlist exe denial", "adapter.execute_subprocess",
         {"argv": ["curl", "https://example.invalid"]}, False),
        ("233 path exe denial", "adapter.execute_subprocess",
         {"argv": ["/bin/echo", "x"]}, False),
        ("233 failing exe denial", "adapter.execute_subprocess",
         {"argv": ["false"]}, False),
        ("233 litebox shell-exec denial", "adapter.litebox_admissible",
         {"task_class": "shell-exec"}, False),
        ("233 litebox fork denial", "adapter.litebox_admissible",
         {"task_class": "code_execution", "extra": {"needs_fork": True}}, False),
        ("234 unknown provider denial", "rpm.peek",
         {"provider": "nope", "now": 1000}, False),
    ]
    for label, op, inp, want_ok in sequence:
        code, via_argv = call(a, op, inp)
        via_stdin = serve.ask(op, inp)
        check(f"{label} argv outcome",
              via_argv["ok"] is want_ok and code == (0 if want_ok else 2),
              via_argv)
        check(f"{label} equal receipt",
              via_argv["receipt_hash"] == via_stdin["receipt_hash"],
              f"{via_argv} vs {via_stdin}")
        check(f"{label} equal body",
              via_argv.get("output", via_argv.get("error"))
              == via_stdin.get("output", via_stdin.get("error")))

    # Spot-check real owner semantics inside the receipts.
    _, reg = call(a, "adapter.register", {"adapter": "nvidia"})
    check("233 register persisted", reg["output"]["registered"] is True, reg)
    _, exe = call(a, "adapter.execute_subprocess",
                  {"argv": ["echo", "lane-n-233"]})
    check("233 execute raw output",
          "lane-n-233" in exe["output"]["raw_output"]
          and exe["output"]["status"] == "success", exe)

    # Comparator mutation: different command, different receipt.
    _, mutated = call(a, "adapter.execute_subprocess",
                      {"argv": ["echo", "lane-n-234"]})
    check("mutation differs", exe["receipt_hash"] != mutated["receipt_hash"])
    _, peek_mut = call(a, "rpm.peek", {"provider": "nvidia", "now": 2000})
    check("234 window expiry mutation",
          peek_mut["ok"] and peek_mut["output"]["window_events"] == 0, peek_mut)

    # SIGKILL restart: registry + rate window survive on disk.
    serve.kill()
    serve2 = Serve(b)
    peek = serve2.ask("rpm.peek", {"provider": "nvidia", "now": 1000})
    check("234 restart window preserved",
          peek["ok"] and peek["output"]["window_events"] == 2
          and peek["output"]["rpm_limit"] == 2, peek)
    over = serve2.ask("rpm.acquire", {"provider": "nvidia", "now": 1000})
    check("234 restart still denied", not over["ok"], over)
    reg2 = serve2.ask("adapter.register", {"adapter": "litebox"})
    check("233 restart registry preserved",
          reg2["ok"] and reg2["output"]["registered"] is True, reg2)
    exe2 = serve2.ask("adapter.execute_subprocess",
                      {"argv": ["echo", "after-restart"]})
    check("233 restart execute",
          exe2["ok"] and "after-restart" in exe2["output"]["raw_output"], exe2)
    serve2.kill()

    print(f"compute-adapters wire e2e: "
          f"{sum(ok for _, ok in CHECKS)}/{len(CHECKS)} checks PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
