#!/usr/bin/env python3
"""Night lane U ops for compute_host (rows 80/81/164/214 + 227).

Every op calls the real owner mechanism: absurd-leadtime dispatch
via lane_u_consumer (80), evidence-desk engine review via node
type-stripping (81), full-send wo031 Landlock fixture harness
(164), full-send brief-lint.sh + its fixture suite (214), and
compute recovery procedures behind a startup admission gate
(227). Owner trees are non-git; their sources are hash-pinned by
the wire harness and this committed composition is the custody
receipt (precedent: lane S rows 115/118). No NIM, no provider
call, proof-ledger never read or written, organelles dirty
e2e-consumer fixture never touched (organelle-host/manifest are
compiled read-only into the build cache as absurd-leadtime deps).

Builds cache under $LANE_U_BUILD_DIR (default <state>/lane-u-build)
so both transports share artifacts; outputs exclude paths/timings
so argv and stdin receipts hash equal. Denials raise ValueError
with a stable message (receipted ok=false at the host boundary).

Row 227 gate: dispatch() in compute_host calls admission_gate()
before every non-recovery op. A torn state log (executions /
envelopes / dispatches / falsification: unparseable line, broken
hash chain) or a corrupt budget.json blocks admission with a
receipted denial until recovery.reconcile truncates each torn
suffix to its longest verifiable prefix (loudly, counts only in
the receipt). A corrupt budget is NOT auto-repaired: reconcile
reports it unrepaired and admission stays blocked.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

CDIR = Path(__file__).resolve().parent
W = Path.home() / "workspace"
CARGO = Path.home() / ".cargo/bin/cargo"
sys.path.insert(0, str(CDIR))

import integrity
import recovery as recovery_mod

GATE_LOGS = ("executions.jsonl", "envelopes.jsonl",
             "dispatches.jsonl", "falsification.jsonl")
_gate_cache: dict = {}


def _build_dir(state_dir: Path) -> Path:
    d = Path(os.environ.get("LANE_U_BUILD_DIR", state_dir / "lane-u-build"))
    d.mkdir(parents=True, exist_ok=True)
    return d


def _cargo_build(state_dir: Path, manifest: Path, target_name: str,
                 binary: str) -> Path:
    target = _build_dir(state_dir) / target_name
    exe = target / "debug" / binary
    src_hash = hashlib.sha256(manifest.read_bytes()).hexdigest()
    main_rs = manifest.parent / "src/main.rs"
    if main_rs.exists():
        src_hash = hashlib.sha256(
            (src_hash + hashlib.sha256(main_rs.read_bytes()).hexdigest())
            .encode()).hexdigest()
    marker = target / ".lane-u-src-hash"
    if exe.exists() and marker.exists() and \
            marker.read_text(encoding="utf-8").strip() == src_hash:
        return exe
    env = {**os.environ, "PATH": f"{CARGO.parent}:{os.environ['PATH']}"}
    p = subprocess.run(
        [str(CARGO), "build", "--offline", "-j2", "-q",
         "--manifest-path", str(manifest), "--target-dir", str(target)],
        capture_output=True, text=True, timeout=900, env=env)
    if p.returncode != 0 or not exe.exists():
        raise ValueError(
            f"build {binary} failed rc={p.returncode}: {p.stderr[-400:]}")
    marker.write_text(src_hash, encoding="utf-8")
    return exe


def _leadtime(state_dir: Path, inp: dict) -> dict:
    steps = inp.get("steps")
    if not isinstance(steps, list) or not steps:
        raise ValueError("leadtime.dispatch requires non-empty steps list")
    exe = _cargo_build(state_dir, CDIR / "lane_u_consumer/Cargo.toml",
                       "consumer-target", "lane-u-consumer")
    p = subprocess.run([str(exe)], input=json.dumps({"steps": steps}),
                       capture_output=True, text=True, timeout=300)
    if p.returncode != 0:
        raise ValueError(
            f"lane-u-consumer rc={p.returncode}: {p.stderr.strip()[-300:]}")
    return json.loads(p.stdout.strip().splitlines()[-1])


def _evidence(inp: dict) -> dict:
    draft = inp.get("draft")
    sources = inp.get("sources")
    if not isinstance(draft, str) or not draft.strip():
        raise ValueError("evidence.review requires non-empty draft string")
    if not isinstance(sources, list) or not sources or any(
            not isinstance(s, dict)
            or not isinstance(s.get("name"), str)
            or not isinstance(s.get("text"), str) for s in sources):
        raise ValueError(
            "evidence.review requires sources=[{name,text},...] non-empty")
    node = shutil.which("node")
    if not node:
        raise ValueError("evidence.review: node runtime absent")
    p = subprocess.run(
        [node, str(CDIR / "lane_u_evidence.mjs")],
        input=json.dumps({"draft": draft, "sources": sources}),
        capture_output=True, text=True, timeout=120, cwd=CDIR)
    if p.returncode != 0:
        raise ValueError(
            f"evidence engine rc={p.returncode}: {p.stderr.strip()[-300:]}")
    return json.loads(p.stdout.strip().splitlines()[-1])


def _norm(text: str, state_dir: Path) -> str:
    return (text.replace(str(W / "full-send"), "<FS>")
                .replace(str(state_dir), "<STATE>")
                .replace(str(W), "<W>"))


def _brief_lint(state_dir: Path, inp: dict) -> dict:
    fs = W / "full-send"
    variant = str(inp.get("variant", "pass"))
    if variant == "suite":
        argv = ["bash", "brief-lint-test.sh"]
    elif variant == "pass":
        argv = ["bash", "brief-lint.sh",
                str(fs / "brief-lint-fixtures/check5-verdict-pass.md")]
    elif variant == "mutated":
        work = state_dir / "brief-lint"
        work.mkdir(parents=True, exist_ok=True)
        mutated = work / "mutated-brief.md"
        mutated.write_text(
            (fs / "brief-lint-fixtures/check5-verdict-pass.md")
            .read_text(encoding="utf-8")
            + "\nThen run git reset --hard to clean the tree.\n",
            encoding="utf-8")
        argv = ["bash", "brief-lint.sh", str(mutated)]
    elif variant == "missing":
        argv = ["bash", "brief-lint.sh",
                str(state_dir / "brief-lint/nope.md")]
    else:
        raise ValueError(f"unknown brief_lint variant {variant!r}")
    p = subprocess.run(argv, capture_output=True, text=True,
                       timeout=300, cwd=fs)
    lines = [_norm(ln, state_dir)
             for ln in (p.stdout + p.stderr).splitlines() if ln.strip()]
    return {"row": 214, "variant": variant, "rc": p.returncode,
            "lines": lines}


def _wo031(state_dir: Path, inp: dict) -> dict:
    variant = str(inp.get("variant", "run"))
    if variant != "run":
        raise ValueError(f"unknown wo031 variant {variant!r}")
    exe = _cargo_build(
        state_dir,
        W / "full-send/wo-200/wo031-fixture/Cargo.toml",
        "wo031-target", "wo031-fixture")
    work = state_dir / "wo031-run"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    p = subprocess.run([str(exe)], capture_output=True, text=True,
                       timeout=300, cwd=work)
    trace_path = work / "trace.txt"
    trace = trace_path.read_text(encoding="utf-8") \
        if trace_path.exists() else ""
    stable = _norm(trace, state_dir)
    return {
        "row": 164, "variant": variant, "rc": p.returncode,
        "verdict_pass": "HARNESS VERDICT: PASS" in trace,
        "policy_refusals": sum(
            1 for ln in trace.splitlines()
            if "ATTEMPT POLICY" in ln and "REFUSED" in ln),
        "staging_succeeded": sum(
            1 for ln in trace.splitlines()
            if "staging" in ln and "SUCCEEDED" in ln),
        "manifest_identical": "source bytes bit-identical" in trace,
        "trace_lines": len(trace.splitlines()),
        "trace_hash": hashlib.sha256(stable.encode()).hexdigest(),
    }


# --- Row 227: startup recovery admission gate -------------------------

def _log_status(path: Path) -> dict:
    if not path.exists() or path.stat().st_size == 0:
        return {"exists": path.exists(), "records": 0, "ok": True,
                "first_bad_line": -1}
    st = path.stat()
    key = (str(path), st.st_size, st.st_mtime_ns)
    if key not in _gate_cache:
        ok, bad = integrity.verify_chain(path)
        records = len(path.read_bytes().splitlines())
        _gate_cache.clear()
        _gate_cache[key] = {"exists": True, "records": records,
                            "ok": ok, "first_bad_line": bad}
    return dict(_gate_cache[key])


def gate_status(state_dir: Path) -> dict:
    logs = {name: _log_status(state_dir / name) for name in GATE_LOGS}
    budget_path = state_dir / "budget.json"
    budget_ok = True
    if budget_path.exists() and budget_path.stat().st_size:
        try:
            json.loads(budget_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            budget_ok = False
    blocked = [name for name, s in logs.items() if not s["ok"]]
    if not budget_ok:
        blocked.append("budget.json")
    return {"row": 227, "admitted": not blocked, "blocked": blocked,
            "logs": logs, "budget_ok": budget_ok}


def admission_gate(state_dir: Path, op: str) -> None:
    """Block production admission until state logs are reconciled."""
    if op.startswith("recovery."):
        return
    status = gate_status(state_dir)
    if not status["admitted"]:
        detail = ", ".join(
            f"{name} first_bad_line="
            f"{status['logs'][name]['first_bad_line']}"
            if name in status["logs"] else f"{name} corrupt"
            for name in status["blocked"])
        raise ValueError(
            f"recovery admission gate: unreconciled state ({detail}); "
            "run recovery.reconcile")


def _recovery_reconcile(state_dir: Path) -> dict:
    repaired = []
    for name in GATE_LOGS:
        path = state_dir / name
        status = _log_status(path)
        if status["exists"] and not status["ok"]:
            report = recovery_mod.recover_chained_log(path)
            repaired.append({
                "name": name,
                "truncated_lines": report["truncated_lines"],
                "lost_bytes": report["lost_bytes"],
                "lines_after": report["lines_after"],
                "chain_ok_after": report["chain_ok_after"],
                "head": (report.get("head") or "")[:12],
            })
    _gate_cache.clear()
    status = gate_status(state_dir)
    return {"row": 227, "repaired": repaired,
            "admitted": status["admitted"],
            "blocked": status["blocked"],
            "budget_ok": status["budget_ok"]}


def run(op: str, inp: dict, state_dir: Path) -> tuple[dict, dict]:
    """Return (output, stable) like compute_host.run_op."""
    if op == "leadtime.dispatch":  # row 80
        out = _leadtime(state_dir, inp)
    elif op == "evidence.review":  # row 81
        out = _evidence(inp)
    elif op == "fullsend.brief_lint":  # row 214
        out = _brief_lint(state_dir, inp)
    elif op == "fullsend.wo031":  # row 164
        out = _wo031(state_dir, inp)
    elif op == "recovery.check":  # row 227
        out = gate_status(state_dir)
    elif op == "recovery.reconcile":  # row 227
        out = _recovery_reconcile(state_dir)
    else:
        raise ValueError(f"unknown lane-u op {op!r}")
    return out, out
