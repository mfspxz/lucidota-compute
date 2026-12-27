#!/usr/bin/env python3
"""Night lane T ops for compute_host (rows 184-188, 195-197,
202-204, 232). Every op calls the real owner mechanism:
babel binary (184), lane_t_consumer over graphapp/lowland/
exchange-core (185-188, 202), lane_t_chimney_consumer over
etl-parse/etl-extract/etl-exchange/etl-retrieve (195-197),
organeyes dispatch.py (203), organeyes-oneshot binary (204),
warroom.pack (232). No NIM, no provider call, proof-ledger
repo never read or written by these ops (exchange-core's
transitive `pl` path dep is compiled read-only into the build
cache; its dirty fixture is untouched).

Builds are cached under $LANE_T_BUILD_DIR (default
<state>/lane-t-build) so both transports share artifacts;
receipts exclude paths/timings, so argv and stdin hash equal.
Denials raise ValueError with a stable message (receipted
ok=false at the host boundary).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import sqlite3
import struct
import subprocess
import sys
from pathlib import Path

CDIR = Path(__file__).resolve().parent
W = Path.home() / "workspace"
CARGO = Path.home() / ".cargo/bin/cargo"


def _build_dir(state_dir: Path) -> Path:
    d = Path(os.environ.get("LANE_T_BUILD_DIR", state_dir / "lane-t-build"))
    d.mkdir(parents=True, exist_ok=True)
    return d


def _cargo_build(state_dir: Path, manifest: Path, target_name: str,
                 binary: str) -> Path:
    target = _build_dir(state_dir) / target_name
    exe = target / "debug" / binary
    # Rebuild when the consumer manifest/main changed since the
    # cached build (owner sources are hash-pinned by the harness).
    src_hash = hashlib.sha256(manifest.read_bytes()).hexdigest()
    main_rs = manifest.parent / "src/main.rs"
    if main_rs.exists():
        src_hash = hashlib.sha256(
            (src_hash + hashlib.sha256(main_rs.read_bytes()).hexdigest()
             ).encode()).hexdigest()
    marker = target / ".lane-t-src-hash"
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


def _run_json(exe: Path, args: list[str], cwd: Path | None = None) -> dict:
    p = subprocess.run([str(exe), *args], capture_output=True, text=True,
                       timeout=300, cwd=cwd)
    if p.returncode != 0:
        raise ValueError(
            f"{exe.name} {args[0] if args else ''} rc={p.returncode}: "
            f"{(p.stderr or p.stdout).strip()[-300:]}")
    return json.loads(p.stdout.strip().splitlines()[-1])


def _consumer(state_dir: Path) -> Path:
    return _cargo_build(state_dir, CDIR / "lane_t_consumer/Cargo.toml",
                        "consumer-target", "lane-t-consumer")


def _chimney_consumer(state_dir: Path) -> Path:
    return _cargo_build(state_dir,
                        CDIR / "lane_t_chimney_consumer/Cargo.toml",
                        "chimney-target", "lane-t-chimney-consumer")


def _babel(state_dir: Path, inp: dict) -> dict:
    exe = _cargo_build(state_dir, W / "babel/Cargo.toml",
                       "consumer-target", "babel")
    batch = str(inp.get("batch", "lane-t"))
    work = state_dir / "babel-work"
    # Fresh receipts dir per batch name; rerun of same batch in a
    # fresh state is identical, same-state rerun is babel's own
    # refuse-overwrite denial (exit 2).
    work.mkdir(parents=True, exist_ok=True)
    manifest = work / "manifest.txt"
    manifest.write_text(str(inp.get("manifest", "")), encoding="utf-8")
    p = subprocess.run([str(exe), "run", "--manifest", str(manifest),
                        "--batch", batch],
                       capture_output=True, text=True, timeout=300, cwd=work)
    summary_path = work / "receipts" / f"{batch}.summary.json"
    if p.returncode != 0:
        verdict = ""
        if summary_path.exists():
            verdict = json.loads(summary_path.read_text(
                encoding="utf-8"))["acceptance_gate"]["verdict"]
        raise ValueError(
            f"babel gate rc={p.returncode} verdict={verdict!r} "
            f"stderr={p.stderr.strip()[-200:]!r}")
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    receipts = (work / "receipts" / f"{batch}.jsonl").read_text(
        encoding="utf-8").splitlines()
    # Receipt lines carry wall_us; hash the stable projection.
    stable = []
    for line in receipts:
        rec = json.loads(line)
        rec.pop("wall_us", None)
        stable.append(json.dumps(rec, sort_keys=True))
    return {
        "row": 184, "batch": batch,
        "total_tests": summary["total_tests"],
        "total_fails": summary["total_fails"],
        "gate_verdict": summary["acceptance_gate"]["verdict"],
        "gate_missing": summary["acceptance_gate"]["missing_coverage"],
        "receipt_lines": len(receipts),
        "receipts_hash": hashlib.sha256(
            "\n".join(stable).encode()).hexdigest(),
    }


def _chimney_retrieve(state_dir: Path, inp: dict) -> dict:
    exe = _chimney_consumer(state_dir)
    work = state_dir / "chimney-retrieve"
    work.mkdir(parents=True, exist_ok=True)
    db = work / "state.sqlite"
    if db.exists():
        db.unlink()
    conn = sqlite3.connect(db)
    conn.executescript(
        "CREATE TABLE chunks (id TEXT PRIMARY KEY, text TEXT);"
        "CREATE TABLE embeddings (chunk_id TEXT, model TEXT, "
        "dimensions INTEGER, config TEXT, source_hash TEXT, "
        "vector BLOB, created_at TEXT, "
        "PRIMARY KEY(chunk_id, model, config));")
    rows = [
        ("c_fts", "zqxj florp", (-1.0, 0.0, 0.0, 0.0)),
        ("c_vec", "ordinary words here", (1.0, 0.0, 0.0, 0.0)),
        ("c_both", "zqxj common", (0.9, 0.1, 0.0, 0.0)),
        ("c_neither", "unrelated filler", (-0.9, 0.0, 0.0, 0.0)),
    ]
    for cid, text, vec in rows:
        conn.execute("INSERT INTO chunks(id, text) VALUES (?, ?)",
                     (cid, text))
        conn.execute(
            "INSERT INTO embeddings VALUES (?, 'm', 4, 'c', 'h', ?, 't')",
            (cid, struct.pack("<4f", *vec)))
    conn.commit()
    conn.close()
    query = str(inp.get("query", "zqxj"))
    vector = inp.get("vector", [1, 0, 0, 0])
    vec_arg = "-" if vector is None else json.dumps(vector)
    args = ["retrieve", str(db), query, vec_arg]
    if inp.get("rebuild"):
        args.append("rebuild")
    return _run_json(exe, args)


def _organeyes_dispatch(state_dir: Path, inp: dict) -> dict:
    src = W / "polymath-factory/work-r1/organeyes/dispatch.py"
    spec = importlib.util.spec_from_file_location("organeyes_dispatch", src)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    work = state_dir / "organeyes-dispatch"
    wo = work / "work-orders"
    waves = work / "waves"
    if work.exists():
        shutil.rmtree(work)
    (wo / "A").mkdir(parents=True)
    (wo / "B").mkdir(parents=True)
    waves.mkdir(parents=True)
    (wo / "A/01-alpha.md").write_text(
        "# A-01\n\n## Prerequisites\n\nNone\n", encoding="utf-8")
    (wo / "A/02-beta.md").write_text(
        "# A-02\n\n## Prerequisites\n\nA-01\n", encoding="utf-8")
    (wo / "B/01-gamma.md").write_text(
        "# B-01\n\n## Prerequisites\n\nA-01..A-02\n", encoding="utf-8")
    variant = str(inp.get("variant", "none-done"))
    if variant in ("alpha-done", "alpha-beta-done"):
        done_dir = waves / "organeyes-w1"
        done_dir.mkdir(parents=True)
        (done_dir / "organeyes-a-01-alpha.done.json").write_text(
            "{}", encoding="utf-8")
        if variant == "alpha-beta-done":
            (done_dir / "organeyes-a-02-beta.done.json").write_text(
                "{}", encoding="utf-8")
    elif variant != "none-done":
        raise ValueError(f"unknown dispatch variant {variant!r}")
    verify = work / "verify-receipt.sh"
    verify.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    verify.chmod(0o755)
    mod.WO_DIR = str(wo)
    mod.WAVES_DIR = str(waves)
    mod.STATE_PATH = str(work / "dispatch-state.json")
    mod.VERIFY = str(verify)
    orders = mod.load_orders()
    done = mod.verified_receipts()
    dispatched = set(inp.get("dispatched", []))
    ready, inflight, blocked, ndone = mod.compute(orders, done, dispatched)
    return {
        "row": 203, "variant": variant,
        "orders": sorted(orders),
        "prereqs": {k: v["prereqs"] for k, v in sorted(orders.items())},
        "ready": sorted(r["lane"] for r in ready),
        "in_flight": sorted(inflight), "blocked": blocked, "done": ndone,
        "wave": mod.next_wave_dir(),
    }


def _organeyes_analytics(state_dir: Path, inp: dict) -> dict:
    exe = _cargo_build(
        state_dir,
        W / "polymath-factory/work-r1/organeyes-oneshot/Cargo.toml",
        "consumer-target", "organeyes")
    work = state_dir / "organeyes-analytics"
    work.mkdir(parents=True, exist_ok=True)
    nodes = work / "nodes.jsonl"
    edges = work / "edges.jsonl"
    variant = str(inp.get("variant", "good"))
    if variant == "good":
        node_rows = [
            {"id": "person:founder", "type": "person", "label": "Founder", "attrs": {}},
            {"id": "company:acme", "type": "company", "label": "Acme", "attrs": {}},
            {"id": "person:ops", "type": "person", "label": "Ops", "attrs": {}},
            {"id": "company:beta", "type": "company", "label": "Beta", "attrs": {}},
        ]
        edge_rows = [
            {"from": "person:founder", "to": "company:acme", "rel": "owns", "attrs": {"source": "lane-t", "confidence": "confirmed"}},
            {"from": "company:acme", "to": "person:ops", "rel": "employs", "attrs": {"source": "lane-t", "confidence": "confirmed"}},
            {"from": "person:ops", "to": "company:beta", "rel": "employs", "attrs": {"source": "lane-t", "confidence": "confirmed"}},
            {"from": "person:founder", "to": "company:beta", "rel": "owns", "attrs": {"source": "lane-t", "confidence": "confirmed"}},
        ]
    elif variant == "empty":
        node_rows, edge_rows = [], []
    else:
        raise ValueError(f"unknown analytics variant {variant!r}")
    nodes.write_text("".join(json.dumps(r) + "\n" for r in node_rows),
                     encoding="utf-8")
    edges.write_text("".join(json.dumps(r) + "\n" for r in edge_rows),
                     encoding="utf-8")
    db = work / "organeyes.db.json"
    p = subprocess.run([str(exe), "ingest", str(nodes), str(edges),
                        "--out", str(db)],
                       capture_output=True, text=True, timeout=120)
    if p.returncode != 0:
        raise ValueError(
            f"organeyes ingest rc={p.returncode}: "
            f"{(p.stderr or p.stdout).strip()[-300:]}")
    out = {"row": 204, "variant": variant, "ingest_rc": 0,
           "db_exists": db.exists()}
    for cmd in ("leverage", "layers"):
        p = subprocess.run([str(exe), cmd, "--db", str(db)],
                           capture_output=True, text=True, timeout=120)
        out[f"{cmd}_rc"] = p.returncode
        parsed = []
        for line in p.stdout.splitlines():
            if line.strip():
                try:
                    parsed.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
        if not parsed:
            parsed = None
        if cmd == "leverage" and isinstance(parsed, list):
            out["leverage_nodes"] = [r.get("node") for r in parsed]
            out["leverage_scores"] = [
                round(r.get("betweenness", r.get("score", 0)), 6)
                if isinstance(r, dict) else None for r in parsed]
        if cmd == "layers":
            out["layers"] = parsed
    # Denial arm: missing DB must fail closed.
    p = subprocess.run([str(exe), "leverage", "--db",
                        str(work / "missing.db.json")],
                       capture_output=True, text=True, timeout=120)
    out["missing_db_rc"] = p.returncode
    return out


def _warroom(inp: dict) -> dict:
    sys.path.insert(0, str(CDIR))
    import warroom
    bundle = inp.get("bundle", {})
    packed = warroom.pack(bundle)  # TypeError on non-dict = denial
    sections = [title for _, title in warroom.SECTIONS
                if f"\n{title}\n" in packed]
    return {
        "row": 232, "sections": sections,
        "evidence_index": "EVIDENCE INDEX" in packed,
        "self_audit": "SELF-AUDIT" in packed,
        "next_actions": "NEXT_ACTIONS" in packed,
        "packed_hash": hashlib.sha256(packed.encode()).hexdigest(),
        "packed_len": len(packed),
    }


def run(op: str, inp: dict, state_dir: Path) -> tuple[dict, dict]:
    """Return (output, stable) like compute_host.run_op."""
    if op == "babel.gate":  # row 184
        out = _babel(state_dir, inp)
    elif op == "graphapp.runtime":  # row 185
        out = _run_json(_consumer(state_dir),
                        ["graphapp-runtime", str(int(inp.get("ticks", 20)))])
    elif op == "graphapp.kernels":  # row 186
        out = _run_json(_consumer(state_dir),
                        ["graphapp-kernels", str(int(inp.get("seed", 42)))])
    elif op == "graphapp.merge":  # row 187
        out = _run_json(_consumer(state_dir), ["graphapp-merge"])
    elif op == "lowland.boundary":  # row 188
        out = _run_json(_consumer(state_dir), ["lowland-boundary"])
    elif op == "chimney.pipeline":  # row 195 (+196 chunk identity)
        work = state_dir / f"chimney-pipeline-{inp.get('variant', 'good')}"
        out = _run_json(_chimney_consumer(state_dir),
                        ["pipeline", str(work),
                         str(inp.get("variant", "good"))])
    elif op == "chimney.exchange":  # row 196
        work = state_dir / "chimney-exchange"
        if work.exists():
            shutil.rmtree(work)
        out = _run_json(_chimney_consumer(state_dir),
                        ["exchange", str(work)])
    elif op == "chimney.retrieve":  # row 197
        out = _chimney_retrieve(state_dir, inp)
    elif op == "exchange.probe":  # row 202
        out = _run_json(_consumer(state_dir),
                        ["exchange-probe", str(int(inp.get("status", 429))),
                         str(inp.get("err", ""))])
    elif op == "organeyes.dispatch":  # row 203
        out = _organeyes_dispatch(state_dir, inp)
    elif op == "organeyes.analytics":  # row 204
        out = _organeyes_analytics(state_dir, inp)
    elif op == "warroom.pack":  # row 232
        out = _warroom(inp)
    else:
        raise ValueError(f"unknown lane-t op {op!r}")
    return out, out
