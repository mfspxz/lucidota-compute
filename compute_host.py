#!/usr/bin/env python3
"""Production composition root for compute (root) rows 218-231 +
233/234 (nim296 wire/production-E2E, night lanes M/N).

One dispatch, two transports: `compute_host.py call --op OP
--input JSON` (argv) and `compute_host.py serve` (stdin JSONL)
both land in `dispatch()`. Every op calls the real owner module
(queue/router/governor/registry/integrity/ledger/envelope/
dispatch/court/independent_verifier/merge/errors) — no second
implementation of any mechanism lives here.

State: `--state DIR` (or $COMPUTE_HOST_STATE) relocates every
mutable owner path (queue, execution ledger + envelopes, dispatch
log, court claims, integrity chain) under one directory, so a
composition instance owns its state exactly like the canon /
fabric hosts. The court proof-ledger index is pointed at a
nonexistent file inside the state dir: this host never reads the
proof-ledger repo (blocked lane), and unbound evidence verdicts
UNKNOWN by design. Envelope sealing uses the owner module's
existing key seam ($PL_SIG_KEY path); no key is generated,
stored, or defaulted here.

`receipt_hash` covers op + input + outcome over a stable
projection (volatile ids/timestamps dropped), so the same command
hashes identically on both transports; a mutated command differs.
Denials are receipted outcomes (ok=false), never silent.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

CDIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CDIR))

import contracts
import court
import dispatch as dispatch_mod
import envelope as envelope_mod
import errors as errors_mod
import governor
import independent_verifier
import integrity
import ledger as ledger_mod
import merge as merge_mod
import queue as queue_mod
import registry as registry_mod
import router
import nvidia_rpm
from adapters import ai_router as ai_router_adapter
from adapters import gemini as gemini_adapter
from adapters import gemini_rpm
from adapters import litebox as litebox_adapter
from adapters import nvidia as nvidia_adapter
from adapters import subprocess_adapter

_ADAPTERS = {
    "subprocess": subprocess_adapter,
    "nvidia": nvidia_adapter,
    "gemini": gemini_adapter,
    "ai_router": ai_router_adapter,
    "litebox": litebox_adapter,
}
# Row 233: fixed executable allowlist at the composition boundary.
# Caller text is argv only, never shell-interpreted; anything else
# is a receipted denial before the owner adapter runs.
_EXEC_ALLOWLIST = {"python3", "echo", "true", "false"}


def configure_state(state_dir: Path) -> Path:
    state_dir.mkdir(parents=True, exist_ok=True)
    queue_mod.QUEUE_PATH = state_dir / "queue.jsonl"
    ledger_mod.LEDGER_PATH = state_dir / "executions.jsonl"
    ledger_mod.ENVELOPES_PATH = state_dir / "envelopes.jsonl"
    dispatch_mod.DISPATCHES_PATH = state_dir / "dispatches.jsonl"
    court.CLAIMS_PATH = state_dir / "claims.jsonl"
    # Never the proof-ledger repo: absent index => evidence unbound.
    court.PL_LEDGER_PATH = state_dir / "pl-absent.jsonl"
    # Rows 233/234: adapter registry/raw output + rate-limiter state
    # are composition-owned too (never the live provider buckets).
    registry_mod.REGISTRY_PATH = state_dir / "registry.json"
    registry_mod.REGISTRY_CHANGES = state_dir / "registry-changes.jsonl"
    registry_mod.EXECUTIONS_PATH = state_dir / "executions.jsonl"
    subprocess_adapter.RAW_DIR = state_dir / "raw"
    litebox_adapter.RAW_DIR = state_dir / "raw"
    nvidia_rpm.STATE_PATH = state_dir / "nvidia_rpm_state.json"
    nvidia_rpm.LOCK_PATH = state_dir / "nvidia_rpm_state.json.lock"
    gemini_rpm.STATE_PATH = state_dir / "gemini_rpm_state.json"
    gemini_rpm.LOCK_PATH = state_dir / "gemini_rpm_state.json.lock"
    return state_dir


def _task(inp: dict) -> contracts.TaskFeatures:
    return contracts.TaskFeatures(
        task_class=str(inp.get("task_class", "inference")),
        extra=dict(inp.get("extra") or {}),
    )


def _str(inp: dict, key: str) -> str:
    v = inp.get(key)
    if not isinstance(v, str) or not v:
        raise ValueError(f"input.{key} must be a non-empty string")
    return v


# Each op returns (output, stable_projection).
def run_op(op: str, inp: dict, state_dir: Path):
    if op == "queue.add":  # row 218
        rec = queue_mod.add(_str(inp, "objective"),
                            str(inp.get("required_artifact", "")))
        out = {"task_id": rec["task_id"], "status": rec["status"],
               "objective": rec["objective"]}
        return out, {"status": rec["status"], "objective": rec["objective"]}
    if op == "queue.claim":  # row 218 CAS: exactly one winner
        version = queue_mod.claim(_str(inp, "task_id"), _str(inp, "claimant"),
                                  now=float(inp.get("now", 1000.0)))
        if version is None:
            raise ValueError("claim lost: task not queued (CAS denial)")
        out = {"claimed": True, "version": version,
               "claimant": inp["claimant"]}
        return out, out
    if op == "queue.pending":  # row 218
        pend = queue_mod.pending()
        out = {"pending": len(pend),
               "objectives": sorted(r["objective"] for r in pend)}
        return out, out
    if op == "router.decide":  # row 219 deterministic replay receipt
        receipt = router.decide(
            _task(inp),
            evaluation_time=str(inp.get("evaluation_time",
                                        "2026-12-27T00:00:00Z")))
        out = {"decision_hash": receipt["decision_hash"],
               "selected_plan": receipt["selected_plan"]}
        return out, out
    if op == "governor.govern":  # row 220 allocation authority + loop guard
        result = governor.govern(
            _task(inp),
            evaluation_time=str(inp.get("evaluation_time",
                                        "2026-12-27T00:00:00Z")),
            _depth=int(inp.get("depth", 0)))
        gov = result["governance"]
        out = {"loop_guard": bool(gov.get("loop_guard")),
               "chosen_source": result["decision"].chosen_source,
               "policy": gov.get("policy"),
               "candidates": sorted(gov.get("candidates") or {})}
        return out, out
    if op == "registry.feasible":  # row 221 measured-only filter
        src = contracts.ComputeSource(identity=contracts.SourceIdentity(
            source_id="host-src", provider_id="host", adapter_id="host"))
        ok, no = registry_mod.feasible(_task(inp), {"host-src": src})
        out = {"feasible": ok, "infeasible": no}
        return out, out
    if op == "integrity.append":  # row 223 hash-chained log
        record = inp.get("record")
        if not isinstance(record, dict):
            raise ValueError("input.record must be an object")
        written = integrity.append_chained(state_dir / "chain.jsonl", record)
        ok, bad = integrity.verify_chain(state_dir / "chain.jsonl")
        out = {"seq": written.get("_seq"), "record_hash": written.get("_record_hash"),
               "chain_ok": ok, "bad_line": bad}
        return out, {"seq": out["seq"], "chain_ok": ok}
    if op == "integrity.verify":  # row 223
        ok, bad = integrity.verify_chain(state_dir / "chain.jsonl")
        out = {"chain_ok": ok, "bad_line": bad}
        return out, out
    if op == "ledger.record":  # row 224 identity gate + envelope emission
        ex = contracts.Execution(
            source_id=str(inp.get("source_id", "")),
            request_hash=str(inp.get("request_hash", "")),
            input_ref=str(inp.get("input_ref", "")),
            status=str(inp.get("status", "ok")))
        rec = ledger_mod.record(ex)  # raises on unidentified execution
        ok, detail = ledger_mod.verify_envelopes()
        out = {"record_hash": rec.get("_record_hash"),
               "count": ledger_mod.count(),
               "envelopes_ok": ok, "envelopes_detail": detail}
        return out, {"count": out["count"], "envelopes_ok": ok}
    if op == "envelope.wrap":  # row 225 canonical seal
        payload = inp.get("payload")
        if not isinstance(payload, dict):
            raise ValueError("input.payload must be an object")
        env = envelope_mod.wrap(_str(inp, "actor"), _str(inp, "claim_id"),
                                str(inp.get("status", "claimed")), payload,
                                ts=str(inp.get("ts", "2026-12-27T00:00:00Z")))
        envelope_mod.verify(env)
        out = {"envelope": env, "verified": True}
        return out, {"seal": env["seal"], "verified": True}
    if op == "envelope.verify":  # row 225 tamper denial
        env = inp.get("envelope")
        if not isinstance(env, dict):
            raise ValueError("input.envelope must be an object")
        envelope_mod.verify(env)  # raises EnvelopeError on tamper
        out = {"verified": True, "claim_id": env.get("claim_id")}
        return out, out
    if op == "dispatch.create":  # row 226 supervised handoff, dup-open refusal
        task_id = _str(inp, "task_id")
        dispatch_id, created = dispatch_mod.create_dispatch_if_no_open(
            None, task_id=task_id,
            expected_artifact=str(inp.get("expected_artifact", "a.md")),
            source="compute-host")
        out = {"created": created, "open": dispatch_mod.open_dispatch_for(task_id) is not None}
        return out, out
    if op == "court.derive":  # row 228 DONE gate verdict from evidence
        evidence = inp.get("evidence") or {}
        if not isinstance(evidence, dict):
            raise ValueError("input.evidence must be an object")
        out_full = court.derive_status(evidence, _str(inp, "claim_id"))
        out = {"verdict": out_full["verdict"], "claim_id": out_full["claim_id"]}
        return out, out
    if op == "verifier.gates":  # row 229 independent 11-gate definitions
        defs = independent_verifier._gate_defs()
        names = [d["gate"] for d in defs]
        if len(names) != len(set(names)):
            raise ValueError("duplicate gate definitions")
        out = {"gates": names, "count": len(names),
               "independent": "independent" in names}
        return out, out
    if op == "merge.gate_naming":  # row 230 G1 naming/ownership gate
        branch = _str(inp, "branch")
        out = {"branch": branch, "naming_ok": bool(merge_mod.gate_naming(branch)),
               "registered": branch in merge_mod.OWNERSHIP}
        return out, out
    if op == "errors.load_json":  # row 231 missing/corrupt policy
        name = _str(inp, "name")
        if "/" in name or name in (".", ".."):
            raise ValueError("input.name must be a plain file name in state dir")
        value, warns = errors_mod.load_json(state_dir / name)
        out = {"value": value,
               "warnings": [{"kind": w.kind, "message": w.message} for w in warns]}
        return out, out
    if op == "adapter.describe":  # row 233 describe per source
        name = _str(inp, "adapter")
        mod = _ADAPTERS.get(name)
        if mod is None:
            raise ValueError(f"unknown adapter {name!r}")
        src = mod.describe()
        caps = sorted(
            ({"name": c.name, "status": c.status}
             for c in src.capabilities.values()),
            key=lambda c: c["name"])
        out = {"adapter": name, "source_id": src.identity.source_id,
               "provider_id": src.identity.provider_id,
               "adapter_id": src.identity.adapter_id,
               "capabilities": caps,
               "authority": {"can_compute": src.authority.can_compute,
                             "can_execute": src.authority.can_execute,
                             "can_write": src.authority.can_write,
                             "can_network": src.authority.can_network}}
        # Capability sets can grow with evidence files; identity +
        # authority are the stable receipt projection.
        stable = {k: out[k] for k in
                  ("adapter", "source_id", "provider_id", "adapter_id",
                   "authority")}
        return out, stable
    if op == "adapter.register":  # row 233 register_<name>
        name = _str(inp, "adapter")
        mod = _ADAPTERS.get(name)
        if mod is None:
            raise ValueError(f"unknown adapter {name!r}")
        key = getattr(mod, f"register_{name}")()
        out = {"adapter": name, "registered_key": key,
               "registered": key in registry_mod.load()}
        return out, out
    if op == "adapter.execute_subprocess":  # row 233 local execute
        argv = inp.get("argv")
        if (not isinstance(argv, list) or not argv
                or not all(isinstance(a, str) and a for a in argv)):
            raise ValueError("input.argv must be a non-empty string list")
        exe = Path(argv[0]).name
        if exe not in _EXEC_ALLOWLIST or "/" in argv[0]:
            raise ValueError(
                f"executable {argv[0]!r} not in allowlist "
                f"{sorted(_EXEC_ALLOWLIST)}")
        timeout = int(inp.get("timeout_s", 10))
        if not 1 <= timeout <= 30:
            raise ValueError("input.timeout_s must be in 1..30")
        ex = subprocess_adapter.execute(argv, timeout=timeout)
        raw = ""
        if ex.raw_output_ref and Path(ex.raw_output_ref).exists():
            raw = Path(ex.raw_output_ref).read_text(errors="replace")
        out = {"status": ex.status, "source_id": ex.source_id,
               "request_hash": ex.request_hash,
               "input_ref": ex.input_ref, "raw_output": raw,
               "error": ex.error}
        stable = {"status": ex.status, "source_id": ex.source_id,
                  "request_hash": ex.request_hash, "raw_output": raw}
        if ex.status != "success":
            raise ValueError(f"subprocess execution {ex.status}: {ex.error}")
        return out, stable
    if op == "adapter.litebox_admissible":  # row 233 admission gate
        ok, reason = litebox_adapter.admissible(_task(inp))
        out = {"admissible": ok, "reason": reason}
        if not ok:
            raise ValueError(reason)
        return out, out
    if op in ("rpm.acquire", "rpm.peek", "rpm.set_limit"):  # row 234
        provider = _str(inp, "provider")
        mod = {"nvidia": nvidia_rpm, "gemini": gemini_rpm}.get(provider)
        if mod is None:
            raise ValueError(f"unknown rpm provider {provider!r}")
        now = inp.get("now")
        now = float(now) if now is not None else None
        if op == "rpm.acquire":
            allowed, state = mod.acquire(int(inp.get("n", 1)), now=now)
            out = {"provider": provider, "allowed": allowed,
                   "rpm_limit": state.get("rpm_limit"),
                   "window_events": state.get("window_events"),
                   "tokens_available": state.get("tokens_available"),
                   "error": state.get("error")}
            if not allowed:
                raise ValueError(
                    f"rate limit denial for {provider}: {state}")
            return out, out
        if op == "rpm.peek":
            state = mod.peek(now=now)
            out = {"provider": provider,
                   "rpm_limit": state.get("rpm_limit"),
                   "window_events": state.get("window_events"),
                   "tokens_available": state.get("tokens_available"),
                   "error": state.get("error")}
            return out, out
        state = mod.set_rpm_limit(int(inp["rpm"]),
                                  reason=str(inp.get("reason", "")),
                                  now=now)
        out = {"provider": provider, "rpm_limit": state.get("rpm_limit"),
               "window_events": state.get("window_events")}
        return out, out
    raise ValueError(f"unknown op {op!r}")


def receipt_hash(op: str, inp: dict, ok: bool, body) -> str:
    preimage = json.dumps({"op": op, "input": inp, "ok": ok, "body": body},
                          sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(preimage.encode()).hexdigest()


def dispatch(op: str, inp: dict, state_dir: Path) -> dict:
    if not isinstance(inp, dict):
        inp = {}
    try:
        output, stable = run_op(op, inp, state_dir)
        return {"ok": True, "op": op,
                "receipt_hash": receipt_hash(op, inp, True, stable),
                "output": output}
    except Exception as e:  # denial is a receipted outcome
        error = f"{type(e).__name__}: {e}"
        return {"ok": False, "op": op,
                "receipt_hash": receipt_hash(op, inp, False, error),
                "error": error}


def dispatch_line(line: str, state_dir: Path) -> dict:
    try:
        req = json.loads(line)
    except json.JSONDecodeError as e:
        return {"ok": False, "verdict": "Rejected",
                "error": f"malformed JSON line: {e}"}
    if not isinstance(req, dict) or not isinstance(req.get("op"), str):
        return {"ok": False, "verdict": "Rejected",
                "error": "request requires string op"}
    return dispatch(req["op"], req.get("input") or {}, state_dir)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="compute_host")
    parser.add_argument("--state", default=os.environ.get(
        "COMPUTE_HOST_STATE", str(CDIR / "host-state")))
    sub = parser.add_subparsers(dest="mode", required=True)
    call = sub.add_parser("call")
    call.add_argument("--op", required=True)
    call.add_argument("--input", default="{}")
    sub.add_parser("serve")
    args = parser.parse_args(argv)
    state_dir = configure_state(Path(args.state))
    if args.mode == "call":
        try:
            inp = json.loads(args.input)
        except json.JSONDecodeError as e:
            print(json.dumps({"ok": False, "verdict": "Rejected",
                              "error": f"malformed --input JSON: {e}"}))
            return 2
        result = dispatch(args.op, inp, state_dir)
        print(json.dumps(result, sort_keys=True, default=str))
        return 0 if result["ok"] else 2
    for line in sys.stdin:
        if line.strip():
            print(json.dumps(dispatch_line(line, state_dir),
                             sort_keys=True, default=str), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
