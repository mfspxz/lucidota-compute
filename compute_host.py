#!/usr/bin/env python3
"""Production composition root for compute (root) rows 218-231 +
233/234 (nim296 wire/production-E2E, night lanes M/N),
compute/pipeline rows 236-238/241-250 (night lane P), and rows
222 (budget) + 235 (burn) + 239/240/251/252 (partition/worker/
wave_reconcile/live_adapters) (night lane S), and rows
184-188/195-197/202-204/232 (night lane T, lane_t_ops), and rows
80/81/164/214 + 227 recovery admission gate (night lane U,
lane_u_ops).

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
import contextlib
import hashlib
import json
import os
import sys
from pathlib import Path

CDIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CDIR))

import budget as budget_mod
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
import burn as burn_mod
import lane_t_ops
import lane_u_ops
from pipeline import allocate as pipe_allocate
from pipeline import artifact_cache as pipe_cache
from pipeline import checks as pipe_checks
from pipeline import code_snapshot as pipe_snapshot
from pipeline import dispatch as pipe_dispatch
from pipeline import driver as pipe_driver
from pipeline import falsification as pipe_falsification
from pipeline import flags as pipe_flags
from pipeline import live_adapters as pipe_live
from pipeline import partition as pipe_partition
from pipeline import prompts as pipe_prompts
from pipeline import receipt_export as pipe_receipt_export
from pipeline import retry as pipe_retry
from pipeline import shadow as pipe_shadow
from pipeline import wave_reconcile as pipe_wave
from pipeline import worker as pipe_worker
from pipeline import workorder as pipe_workorder

# Row 251: wave_reconcile.reconcile imports top-level `falsification`
# from FALSIFICATION.parent/pipeline; the composition instance owns
# its falsification log under --state, so bind the already-imported
# owner module under that name instead of the live tree.
sys.modules.setdefault("falsification", pipe_falsification)

# Row 247: import-time live-module audit, taken before configure_state
# relocates module state paths (that relocation is legitimate
# composition and the audit correctly reports it as object drift
# afterwards; the import-time audit is the code-identity evidence).
_IMPORT_AUDIT = pipe_snapshot._audit_live_modules()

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
    # Row 222: scarce-budget files are composition-owned (never the
    # live nvidia-usage counter/budget/quality files).
    budget_mod.COMPUTE_DIR = state_dir
    budget_mod.BUDGET_JSON = state_dir / "budget.json"
    budget_mod.CALLS_JSONL = state_dir / "calls.jsonl"
    budget_mod.QUALITY_JSON = state_dir / "capability.json"
    # Row 235: burn engine state (status/stop/outputs/fold/queue) is
    # composition-owned; its ledger_note subprocess is pointed at an
    # absent script so this host never writes the operator ledger,
    # and CDIR relocation keeps measured_rates on state executions.
    burn_mod.CDIR = state_dir
    burn_mod.OUTDIR = state_dir / "burn-outputs"
    burn_mod.STOPFILE = state_dir / "burn.STOP"
    burn_mod.STATUSPATH = state_dir / "burn.STATUS.json"
    burn_mod.DISPATCH_FOLD_PATH = state_dir / "dispatch-fold.jsonl"
    burn_mod.LEDGER_PY = state_dir / "ledger-absent.py"
    burn_mod.Q.QUEUE_PATH = state_dir / "queue.jsonl"
    # Row 240: worker's private supervision-dispatch instance shares
    # the composition dispatch log.
    pipe_worker._dispatch_module.DISPATCHES_PATH = (
        state_dir / "dispatches.jsonl")
    # Row 251: wave register/falsification/witness under state.
    pipe_wave.REGISTER = state_dir / "defect-register.md"
    pipe_wave.FALSIFICATION = state_dir / "wave-falsification.jsonl"
    pipe_wave.WITNESS = state_dir / "wave-falsification.witness.json"
    # Row 252: raw-output containment root under state (fake
    # _generate seam only; no provider call from this host).
    pipe_live.ADAPTERS_DIR = state_dir / "adapters"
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


def _env_override(overrides: dict):
    """Set env vars for one op, return a restore callable. Pipeline
    flags/scope read env at call time by design; the composition
    boundary supplies them explicitly instead of inheriting ambient
    process state, and always restores."""
    saved = {k: os.environ.get(k) for k in overrides}
    for k, v in overrides.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = str(v)

    def restore():
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    return restore


def _fixed_now(inp: dict):
    from datetime import datetime, timezone
    raw = str(inp.get("now_iso", "2026-12-27T00:00:00Z"))
    dt = datetime.strptime(raw, "%Y-%m-%dT%H:%M:%SZ").replace(
        tzinfo=timezone.utc)
    return dt, raw


def _shadow_govern(proposal: dict) -> dict:
    """govern_fn adapter for shadow plans: the real governor over the
    queue record carried in the proposal (same composition glue as
    burn.py._shadow_govern). Fail-closed: any problem denies."""
    rec = proposal.get("queue_record") or {}
    try:
        extra = dict(rec.get("extra") or {})
        extra.setdefault("task_id", rec.get("task_id", ""))
        extra.setdefault("purpose", "shadow-plan")
        d = governor.govern(contracts.TaskFeatures(
            task_class=str(rec.get("task_class", "inference")),
            input_size=int(rec.get("input_size", 10)),
            extra=extra), proposer="shadow")
        dec = d.get("decision")
        src = getattr(dec, "chosen_source", None)
        if not src:
            return {"allowed": False, "reason_code": "UNAVAILABLE",
                    "governor_receipt_ref": "",
                    "detail": str(getattr(dec, "reason", ""))[:120]}
        return {"allowed": True,
                "governor_receipt_ref": getattr(dec, "decision_id", ""),
                "reason_code": "ALLOW", "chosen_source": src}
    except Exception as exc:
        return {"allowed": False, "reason_code": "UNAVAILABLE",
                "governor_receipt_ref": "",
                "detail": f"{type(exc).__name__}: {exc}"[:120]}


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
    if op == "pipeline.flags":  # row 236 mode + kill switch, call-time env
        restore = _env_override({
            "PIPELINE_MODE": inp.get("mode_env"),
            "PIPELINE_KILL": inp.get("kill_env")})
        try:
            out = {"mode": pipe_flags.mode(),
                   "killed": pipe_flags.killed(),
                   "enabled": pipe_flags.enabled()}
        finally:
            restore()
        return out, out
    if op in ("pipeline.allocate_reserve", "pipeline.allocate_snapshot"):
        # row 237 tiered quota allocator, log under state, fixed clock
        dt, _ = _fixed_now(inp)
        log_path = state_dir / "pipeline-reservations.jsonl"
        # Kill-and-replay is the owner contract: a fresh coordinator
        # does not read the log, replay_log() rebuilds accounting +
        # idempotency index after a crash/restart.
        if log_path.exists():
            coord = pipe_allocate.QuotaCoordinator.replay_log(
                str(log_path), now_fn=lambda: dt)
        else:
            coord = pipe_allocate.QuotaCoordinator(
                log_path=str(log_path), now_fn=lambda: dt)
        if op == "pipeline.allocate_snapshot":
            out = {"snapshot": coord.snapshot()}
            return out, out
        provider = str(inp.get("provider", "nvidia"))
        pool_id = pipe_allocate.pool_id_for_provider(provider)
        if not pool_id:
            raise ValueError(f"unknown provider {provider!r}: no pool")
        req = {"task_id": _str(inp, "task_id"),
               "attempt_id": _str(inp, "attempt_id"),
               "units": int(inp.get("units", 1))}
        if inp.get("idempotency_key"):
            req["idempotency_key"] = str(inp["idempotency_key"])
        res = coord.reserve(pool_id, req)
        if res.get("refused"):
            raise ValueError(
                f"reserve refused {res.get('reason_code')}: "
                f"{res.get('detail')}")
        snap = coord.snapshot()
        out = {"pool_id": pool_id, "task_id": res["task_id"],
               "units": res["units"], "state": res["state"],
               "expires_ts": res.get("expires_ts"),
               "held": snap[pool_id]["held"],
               "limit": snap[pool_id]["limit"]}
        return out, out
    if op == "pipeline.workorder_parse":  # row 238 structural parser
        text = _str(inp, "text")
        pw, errors = pipe_workorder.parse_workorder(
            text, created_at="2026-12-27T00:00:00Z",
            created_by="compute-host")
        if errors or pw is None:
            raise ValueError(f"workorder parse refused: {errors}")
        d = pw.to_dict()
        ok, verrs = pipe_workorder.validate_parsed(d)
        if not ok:
            raise ValueError(f"workorder validate refused: {verrs}")
        out = {"work_order_id": d["work_order_id"],
               "objective": d["objective"],
               "goals": [g["n"] for g in d["goals"]],
               "goal_types": [g["type"] for g in d["goals"]],
               "schema": d["schema"], "valid": True}
        return out, out
    if op == "pipeline.driver_plan":  # row 241 dry-run plan, no dispatch
        text = _str(inp, "text")
        plan = pipe_driver.plan_dry_run(
            text, hashlib.sha256(text.encode()).hexdigest(),
            str(inp.get("run_id", "run-host")))
        if not plan.get("ok"):
            raise ValueError(f"driver plan refused: {plan.get('errors')}")
        out = {"ok": True, "work_order_id": plan["work_order_id"],
               "objective": plan["objective"], "n_goals": plan["n_goals"],
               "t3_units": plan["t3_units"], "t2_bundles": plan["t2_bundles"],
               "allocations": len(plan["allocations"]),
               "alloc_tiers": sorted(a["tier"] for a in plan["allocations"]),
               "refusals": len(plan.get("refusals") or [])}
        return out, out
    if op == "pipeline.checks_compare":  # row 242 deterministic check gate
        content = _str(inp, "content")
        expected = str(inp.get(
            "expected_sha256",
            hashlib.sha256(content.encode()).hexdigest()))
        acceptance = {"expected_sha256": expected}
        if inp.get("lines") is not None:
            acceptance["checks"] = [{"field": "lines", "cmp": "eq",
                                     "value": int(inp["lines"])}]
        artifact = {"task_id": str(inp.get("task_id", "t-host")),
                    "content": content,
                    "measured": {"lines": int(inp.get("measured_lines",
                                                      inp.get("lines", 0)))}}
        result = pipe_checks.compare_calculate(artifact, acceptance)
        out = {"passed": result.passed, "op": result.op,
               "measured": result.measured}
        if result.passed is not True:
            raise ValueError(
                f"check gate refused: passed={result.passed} "
                f"measured={result.measured}")
        return out, out
    if op == "pipeline.retry_next":  # row 243 per-class retry + dead-letter
        failure_class = _str(inp, "failure_class")
        attempt = int(inp.get("attempt", 1))
        tier = int(inp.get("tier", 3))
        action = pipe_retry.next_action(failure_class, attempt, tier)
        out = {"action": action,
               "backoff_s": pipe_retry.backoff_for(
                   failure_class, attempt, tier),
               "failure_class": failure_class, "attempt": attempt,
               "tier": tier}
        if action == "dead_letter" and inp.get("task_id"):
            _, ts = _fixed_now(inp)
            pipe_retry.write_dead_letter(
                str(inp["task_id"]), tier, failure_class, attempt,
                str(inp.get("reason", "host wire")),
                path=state_dir / "dead-letter.jsonl", ts=ts)
            out["dead_letters"] = len(pipe_retry.read_dead_letters(
                state_dir / "dead-letter.jsonl"))
        return out, out
    if op == "pipeline.shadow_plan_compare":  # row 244 shadow plan+compare
        dt, _ = _fixed_now(inp)
        records = inp.get("records")
        if not isinstance(records, list) or not records:
            raise ValueError("input.records must be a non-empty list")
        shadow_dir = state_dir / "shadow"
        shadow_dir.mkdir(parents=True, exist_ok=True)
        # Composition: the governor dispositions over registered
        # sources; a fresh state registry starts empty, so register
        # the local + nvidia adapters (described/registered only,
        # no provider call) before governing.
        subprocess_adapter.register_subprocess()
        nvidia_adapter.register_nvidia()
        plan = pipe_shadow.build_shadow_plan(
            queue_records=records,
            quota_observation={"nvidia_paused": True},
            govern_fn=_shadow_govern,
            cycle=int(inp.get("cycle", 7)),
            window_id=str(inp.get("window_id", "w-host")),
            now_fn=lambda: dt,
            plans_path=shadow_dir / "plans.jsonl",
            shadow_log_dir=shadow_dir / "shq")
        if plan.get("allocator_crashes"):
            raise ValueError(
                f"shadow allocator crash recorded: "
                f"{plan.get('crash_detail')}")
        actuals = []
        for a in plan["allocations"]:
            provider = str(inp.get("actual_provider", a["provider"]))
            model = str(inp.get("actual_model", a["model"]))
            actuals.append({"task_id": a["queue_task_id"],
                            "provider": provider, "model": model,
                            "ts": "2026-12-27T00:00:00Z"})
        receipts = pipe_shadow.compare_shadow(
            plan=plan, actual_dispatches=actuals,
            window_id=str(inp.get("window_id", "w-host")),
            cycle=int(inp.get("cycle", 7)), now_fn=lambda: dt,
            receipts_path=shadow_dir / "receipts.jsonl")
        verified = pipe_shadow.verify_receipts(
            shadow_dir / "receipts.jsonl")
        chain = pipe_shadow.verify_plan_chain(
            pipe_shadow.load_verified_plans(shadow_dir / "plans.jsonl"))
        out = {"plan_id": plan["plan_id"],
               "allocations": len(plan["allocations"]),
               "queue_task_ids": [a["queue_task_id"]
                                  for a in plan["allocations"]],
               "providers": [a["provider"] for a in plan["allocations"]],
               "refusals": len(plan.get("refusals") or []),
               "classes": [r["payload"]["class"] for r in receipts],
               "receipts_verified": verified["receipts"],
               "plan_chain_violations": chain}
        return out, out
    if op == "pipeline.dispatch_gate":  # row 245 canary gate + reconcile
        _, ts = _fixed_now(inp)
        spec = {"round": 7, "kind": "k",
                "objective": str(inp.get("objective", "obj-0")),
                "required_artifact": str(inp.get("required_artifact",
                                                 "ra-0"))}
        slot = pipe_shadow.slot_id_for("gemini", 7, spec)
        plan = {"schema": "shadow-plan/1", "plan_id": "shplan-host",
                "window_id": "w-host", "cycle": 1, "ts": ts,
                "allocations": [{"task_id": "pa-0", "queue_task_id": "",
                                 "stream_slot": slot, "tier": 3}]}
        gate_path = state_dir / "dispatch-gate.jsonl"
        restore = _env_override({
            "PIPELINE_MODE": "enforced",
            "PIPELINE_CANARY_SCOPE": pipe_dispatch.SCOPE_SYNTHETIC_STREAM,
            "PIPELINE_KILL": None})
        try:
            request = {"task_id": "",
                       "slot_id": str(inp.get("slot_id", slot)),
                       "lane": "gemini", "source": "synthetic-dispatch"}
            verdict = pipe_dispatch.check(
                request, plan=plan, receipts_path=gate_path,
                now_fn=lambda: ts)
            recon = pipe_dispatch.reconcile(
                fold=[{"key": slot, "slot_id": slot, "mode": "enforced",
                       "terminal": "completed"}],
                plan=plan, receipts_path=gate_path,
                out_path=state_dir / "dispatch-reconcile.jsonl",
                now_fn=lambda: ts)
        finally:
            restore()
        gate = pipe_dispatch.verify_gate_receipts(gate_path)
        out = {"allowed": verdict["allowed"], "mode": verdict["mode"],
               "slot_id": slot, "gate_receipts": gate["receipts"],
               "reconcile_ok": recon["ok"],
               "reconcile_counts": recon["counts"]}
        if not recon["ok"]:
            raise ValueError(f"dispatch reconcile refused: {recon}")
        return out, out
    if op == "pipeline.falsification_append":  # row 246 chained log
        log_path = state_dir / "falsification.jsonl"
        if not log_path.exists():
            log_path.write_text("", encoding="utf-8")
        witness = state_dir / "falsification.witness.json"
        fields = {"claim_id": _str(inp, "claim_id"),
                  "severity": str(inp.get("severity", "HIGH"))}
        entry = pipe_falsification.append(
            log_path, fields, witness_path=witness)
        report: list = []
        violations = pipe_falsification.verify(
            log_path, witness_path=witness, anchor_report=report)
        out = {"seq": entry["seq"], "claim_id": fields["claim_id"],
               "violations": violations,
               "anchor_note": bool(report)}
        if violations:
            raise ValueError(f"falsification verify refused: {violations}")
        return out, out
    if op == "pipeline.falsification_verify":  # row 246 tamper control
        content = _str(inp, "content")
        log_path = state_dir / "falsification-verify.jsonl"
        log_path.write_text(content, encoding="utf-8")
        report = []
        violations = pipe_falsification.verify(
            log_path, witness_path=state_dir / "falsification.witness.json",
            anchor_report=report)
        out = {"violations": violations, "anchor_note": bool(report)}
        if violations:
            raise ValueError(f"falsification verify refused: {violations}")
        return out, out
    if op == "pipeline.code_snapshot_audit":  # row 247 drift audit
        snap = pipe_snapshot._snapshot_import_time_digests()
        digests = snap.get("digests") or {}
        live = pipe_snapshot._audit_live_modules()
        probe_file = str(inp.get("probe_file", "pipeline/flags.py"))
        out = {"files": len(digests),
               "import_drift": _IMPORT_AUDIT.get("drift"),
               "live_drift_count": len(live.get("drift") or []),
               "audited": len(_IMPORT_AUDIT.get("audited") or []),
               "probe_file": probe_file,
               "probe_digest": digests.get(probe_file)}
        if _IMPORT_AUDIT.get("drift"):
            raise ValueError(
                f"code snapshot import drift: {_IMPORT_AUDIT['drift']}")
        expected = inp.get("expected_digest")
        if expected is not None and expected != digests.get(probe_file):
            raise ValueError(
                f"code snapshot digest mismatch for {probe_file}")
        stable = {"files": out["files"],
                  "import_drift": out["import_drift"],
                  "probe_file": probe_file}
        return out, stable
    if op == "pipeline.prompts_register_pin":  # row 248 prompt registry
        # Owner registry is process-memory; the composition instance
        # owns its registrations under --state and rehydrates the
        # owner PromptRegistry per op (immutability/sha validation
        # stay in the owner module).
        prompt_id = _str(inp, "prompt_id")
        version = str(inp.get("version", "1"))
        text = _str(inp, "text")
        digest = str(inp.get(
            "sha256", hashlib.sha256(text.encode()).hexdigest()))
        store_path = state_dir / "prompts.json"
        stored = []
        if store_path.exists():
            stored = json.loads(store_path.read_text(encoding="utf-8"))
        registry = pipe_prompts.PromptRegistry()
        for entry in stored:
            registry.register(entry["prompt_id"], entry["version"],
                              entry["text"], entry["sha256"])
        registry.register(prompt_id, version, text, digest)
        if not any(e["prompt_id"] == prompt_id
                   and e["version"] == version for e in stored):
            stored.append({"prompt_id": prompt_id, "version": version,
                           "text": text, "sha256": digest})
            store_path.write_text(json.dumps(stored, sort_keys=True),
                                  encoding="utf-8")
        pin_version, pin_digest = registry.pin(prompt_id)
        out = {"prompt_id": prompt_id, "version": pin_version,
               "sha256": pin_digest,
               "text_matches": registry.get(prompt_id, version) == text,
               "registered": len(stored),
               "default_pin": list(pipe_prompts.pin(
                   pipe_prompts.DEFAULT_PROMPT_ID))}
        return out, out
    if op in ("pipeline.artifact_cache_store",
              "pipeline.artifact_cache_lookup"):  # row 249 content cache
        key = pipe_cache.cache_key(
            _str(inp, "goal"), _str(inp, "relpath"),
            _str(inp, "code_digest"))
        base = state_dir / "artifact-cache"
        base.mkdir(parents=True, exist_ok=True)
        if op == "pipeline.artifact_cache_store":
            before = pipe_cache.lookup(key, base=base)
            pipe_cache.store(key, _str(inp, "artifact").encode(),
                             {}, base=base)
            after = pipe_cache.lookup(key, base=base)
            out = {"key": key, "hit_before": before is not None,
                   "hit_after": after is not None,
                   "artifact": after.decode() if after else None}
            return out, out
        hit = pipe_cache.lookup(key, base=base)
        out = {"key": key, "hit": hit is not None,
               "artifact": hit.decode() if hit else None}
        if inp.get("expect_hit") and hit is None:
            raise ValueError("artifact cache miss (corrupt or absent "
                             "entry is never served)")
        return out, out
    if op == "pipeline.receipt_export":  # row 250 in-toto/SLSA export
        receipt = inp.get("receipt")
        if not isinstance(receipt, dict):
            raise ValueError("input.receipt must be an object")
        wo_sha = receipt.get("work_order_sha256") or ""
        if len(str(wo_sha)) != 64:
            raise ValueError("receipt.work_order_sha256 must be 64 hex")
        receipt_path = state_dir / "run-receipt.json"
        receipt_path.write_text(
            json.dumps(receipt, sort_keys=True), encoding="utf-8")
        export_path = pipe_receipt_export.write_export(receipt_path)
        statement = json.loads(export_path.read_text(encoding="utf-8"))
        out = {"statement_type": statement.get("_type"),
               "subjects": [s.get("name")
                            for s in statement.get("subject") or []],
               "predicate_type": statement.get("predicateType"),
               "export_file": export_path.name}
        return out, out
    if op == "budget.configure":  # row 222 composition-owned budget files
        if inp.get("corrupt"):
            (state_dir / "budget.json").write_text(
                "{not json", encoding="utf-8")
        else:
            est = inp.get("estimate", None)
            (state_dir / "budget.json").write_text(json.dumps(
                {"provider_budget_estimate": est}), encoding="utf-8")
        used = int(inp.get("used", 0))
        (state_dir / "calls.jsonl").write_text(
            "".join('{"call": %d}\n' % i for i in range(used)),
            encoding="utf-8")
        if inp.get("quality") is not None:
            (state_dir / "capability.json").write_text(json.dumps(
                {"quality": inp["quality"]}), encoding="utf-8")
        out = {"estimate": inp.get("estimate"), "used": used,
               "corrupt": bool(inp.get("corrupt"))}
        return out, out
    if op in ("budget.check", "budget.quota", "budget.boost",
              "budget.suggest", "budget.propose"):  # row 222
        task = contracts.TaskFeatures(
            task_class=str(inp.get("task_class", "inference")),
            extra=dict(inp.get("extra") or {}))
        source = str(inp.get("source_id", "nvidia/test"))
        if op == "budget.check":
            used = inp.get("used")
            allowed, reason = budget_mod.check(
                source, task,
                used=int(used) if used is not None else None)
            out = {"allowed": allowed, "reason": reason,
                   "category": budget_mod._category(task)}
            if not allowed:
                raise ValueError(f"budget check refused: {reason}")
            return out, out
        if op == "budget.quota":
            out = {"quota": budget_mod.quota_state(),
                   "ceilings": budget_mod.CEILINGS,
                   "remaining": budget_mod.remaining_estimate()}
            return out, out
        if op == "budget.boost":
            boost, why = budget_mod.strategic_boost(source, task)
            info, info_why = budget_mod.information_value(task)
            out = {"boost": boost, "why": why, "info": info,
                   "info_why": info_why}
            return out, out
        if op == "budget.suggest":
            s = budget_mod.suggest_quota_work()
            out = {"remaining_estimate": s["remaining_estimate"],
                   "utilization": s["utilization"],
                   "expiry": s["expiry"],
                   "suggestions": len(s["suggestions"]),
                   "backlog": [b.get("description")
                               for b in s["production_backlog"]]}
            return out, out
        rec = budget_mod.propose_quota_work(
            _str(inp, "description"), float(inp.get("value", 0.5)),
            list(inp.get("characterizes") or []))
        out = {"description": rec["description"], "value": rec["value"],
               "characterizes": rec["characterizes"]}
        return out, out
    if op == "burn.pipeline_cycle":  # row 235 dry-run pipeline cycle
        text = _str(inp, "text")
        wo_path = state_dir / "pipeline-workorder.txt"
        wo_path.write_text(text, encoding="utf-8")
        runs = state_dir / "burn-runs"
        runs.mkdir(parents=True, exist_ok=True)
        run_dir = runs / f"run-{len(list(runs.iterdir())):03d}"
        restore = _env_override({
            "PIPELINE_MODE": inp.get("mode_env", "enforced"),
            "PIPELINE_KILL": inp.get("kill_env")})
        try:
            # burn.log() prints to stdout; the serve transport owns
            # stdout as JSONL, so owner log lines go to stderr.
            with contextlib.redirect_stdout(sys.stderr):
                result = burn_mod.run_pipeline_cycle(
                    wo_path, run_dir=run_dir)
        finally:
            restore()
        receipt = result.get("receipt") or {}
        out = {"path": result["path"], "flags": result["flags"],
               "partition": receipt.get("partition"),
               "counts": receipt.get("counts"),
               "refusals": len(receipt.get("refusals") or []),
               "error": result.get("error")}
        return out, out
    if op == "burn.status":  # row 235 budget guard + status file
        with contextlib.redirect_stdout(sys.stderr):
            burn_mod.budget_guard()
            burn_mod.write_status({"cycle": int(inp.get("cycle", 1))})
        st = json.loads(burn_mod.STATUSPATH.read_text(encoding="utf-8"))
        out = {"cycle": st.get("cycle"),
               "nvidia_paused": st["nvidia_paused"],
               "counts": st["counts"],
               "queue_pending": st["queue_pending"],
               "ai_router_live": st["ai_router_live"]}
        return out, out
    if op == "burn.ai_router_flip":  # row 235 unreachable => deregister
        cf = inp.get("cf") or {"ai-router": {"reachable": False}}
        with contextlib.redirect_stdout(sys.stderr):
            msg = burn_mod.ai_router_flip(cf)
        out = {"msg": msg,
               "registered": burn_mod.AI_ROUTER_KEY
               in registry_mod.load()}
        return out, out
    if op == "pipeline.partition":  # row 239 partition + group
        pw = inp.get("pw")
        if pw is None:
            text = _str(inp, "text")
            parsed, errors = pipe_workorder.parse_workorder(
                text, created_at="2026-12-27T00:00:00Z",
                created_by="compute-host")
            if errors or parsed is None:
                raise ValueError(f"workorder parse refused: {errors}")
            pw = parsed.to_dict()
        if not isinstance(pw, dict):
            raise ValueError("input.pw must be an object")
        units = pipe_partition.partition_checklist(pw)
        bundles = pipe_partition.group_related(pw, units)
        out = {"t3_units": len(units), "t2_bundles": len(bundles),
               "unit_refs": sorted(str(u.get("goal_ref"))
                                   for u in units),
               "bundle_refs": sorted(
                   str(b.get("bundle_id"))[:18] for b in bundles),
               "partition_hash": pipe_partition.partition_hash(
                   units, bundles),
               "standalone": [pipe_partition.can_standalone(g, pw)
                              for g in pw.get("goals") or []],
               "estimate_tokens": pipe_partition.estimate_tokens(
                   str(inp.get("probe_text", "hello world")))}
        return out, out
    if op == "pipeline.worker_run":  # row 240 supervised single unit
        scenario = str(inp.get("scenario", "success"))
        version, sha = pipe_prompts.pin(
            pipe_prompts.DEFAULT_PROMPT_ID)
        prompt_text = pipe_prompts.get(
            pipe_prompts.DEFAULT_PROMPT_ID, version)
        unit = {
            "schema": "lucidota-sched/1#worker-assignment-envelope",
            "unit_id": str(inp.get("unit_id", "t3-host0000001")),
            "tier": 3,
            "work_order_id": "wo-host-0001",
            "goal_n": 1, "goal_ref": "1",
            "inputs": {"title": str(inp.get("title", "Host unit")),
                       "body": str(inp.get("body", "Do it.")),
                       "context_refs": ["objective",
                                        "development_rules"]},
            "output": {"completion_command": "done"},
            "completion": "done",
            "prompt_ref": {"prompt_id": pipe_prompts.DEFAULT_PROMPT_ID,
                           "version": version, "sha256": sha},
        }
        envelope = pipe_worker.t3_envelope(unit, prompt_text)
        alloc = {"task_id": str(inp.get("task_id", "task-host-1")),
                 "tier": int(inp.get("alloc_tier", 3)),
                 "unit_ref": unit["unit_id"], "provider": "fake",
                 "model": "fake-model", "reservation_id": "rsv-host",
                 "quota_snapshot": {},
                 "governor_receipt_ref": "gov-host",
                 "decided_at": "2026-12-27T00:00:00Z"}

        class _HostAdapter:
            """Deterministic local adapter (0 provider calls)."""
            def execute(self, env):
                if scenario == "exception":
                    raise RuntimeError("host adapter boom")
                if scenario == "malformed":
                    return "not-a-dict"
                return {
                    "artifact_text": str(inp.get(
                        "artifact_text", "unit output")),
                    "response": inp.get("response"),
                    "elapsed_seconds": float(inp.get("elapsed", 0)),
                }
        attempt = pipe_worker.run_unit(
            envelope, alloc, _HostAdapter(),
            attempt_index=int(inp.get("attempt", 0)),
            timeout_seconds=int(inp.get("timeout_s", 30)),
            artifact_dir=state_dir / "worker-artifacts",
            now_fn=lambda: "2026-12-27T00:00:00Z")
        receipt = attempt.receipt or {}
        verified = None
        tamper_violations = None
        if attempt.terminal_state == "completed":
            artifact_bytes = Path(attempt.artifact_ref).read_bytes()
            verified = pipe_worker.verify_receipt(
                receipt, envelope, artifact_bytes)
            tamper_violations = pipe_worker.verify_receipt(
                receipt, envelope, artifact_bytes + b"tamper")
        out = {"terminal_state": attempt.terminal_state,
               "task_id": attempt.task_id, "tier": attempt.tier,
               "attempt": attempt.attempt,
               "envelope_sha256": receipt.get("envelope_sha256"),
               "artifact_sha256": receipt.get("artifact_sha256"),
               "failure_reason": receipt.get("failure_reason"),
               "violations": receipt.get("violations"),
               "content_flags": receipt.get("content_flags"),
               "receipt_verified": verified,
               "tamper_violations": tamper_violations,
               "artifact_exists": bool(attempt.artifact_ref)
               and Path(attempt.artifact_ref).exists()}
        return out, out
    if op == "pipeline.wave_reconcile":  # row 251 separate counts
        if inp.get("register") is not None:
            pipe_wave.REGISTER.write_text(
                str(inp["register"]), encoding="utf-8")
        if inp.get("falsification") is not None:
            pipe_wave.FALSIFICATION.write_text(
                str(inp["falsification"]), encoding="utf-8")
        wave = int(inp.get("wave", 7))
        table = pipe_wave.reconcile(wave)
        md = pipe_wave.render_md(table)
        out = {"wave": wave,
               "new_defects": table["new_defects"],
               "verified_closures": {
                   k: table["verified_closures"][k]
                   for k in ("fix_claim_proven",
                             "register_closure_claims")},
               "reopened": table["reopened_defects"],
               "standing_high": table["standing_high"],
               "coverage_scopes":
                   table["class_level_coverage"]["scopes"],
               "integrity_failures":
                   table["integrity_failures"]["count"],
               "unknown_claims": table["unknown_claims"],
               "md_sha256": hashlib.sha256(md.encode()).hexdigest(),
               "md_has_separate_counts": "never collapsed" in md}
        return out, out
    if op == "pipeline.live_adapter":  # row 252 fake _generate seam
        provider = str(inp.get("provider", "gemini"))
        scenario = str(inp.get("scenario", "success"))
        usage_log = state_dir / "live-usage.jsonl"

        def fake_generate(prompt, max_tokens):
            if scenario == "raise":
                raise RuntimeError("429 rate limited (fake)")
            if scenario == "malformed":
                return "not-a-dict"
            if scenario == "error_status":
                return {"status": "error",
                        "error": {"message": "fake provider error"}}
            if scenario == "outside_raw":
                return {"status": "success",
                        "raw_output_ref": "/etc/passwd",
                        "output_tokens": 3,
                        "cost": {"prompt_tokens": 5,
                                 "total_tokens": 8}}
            return {"status": "success",
                    "raw_output_ref": "",
                    "output_tokens": 3,
                    "cost": {"prompt_tokens": 5, "total_tokens": 8},
                    "execution_id": "exec-host-1",
                    "text": str(inp.get("artifact_text",
                                        "live artifact"))}
        # _read_text returns "" without a raw ref; success text rides
        # the raw file inside the adapter raw dir for gemini/deepseek.
        envelope = {"envelope_id": "env-host-1", "tier": 3,
                    "unit_ref": "t3-host", "run_id": "run-host",
                    "prompt_text": str(inp.get("prompt_text",
                                               "pinned prompt")),
                    "context_scope": {"objective": "host objective"}}
        if scenario == "success":
            raw_dir = pipe_live._raw_dir()
            raw_dir.mkdir(parents=True, exist_ok=True)
            raw_file = raw_dir / "lane-s-host-raw.txt"
            raw_file.write_text(
                str(inp.get("artifact_text", "live artifact")),
                encoding="utf-8")

            def fake_generate(prompt, max_tokens, _f=str(raw_file)):
                return {"status": "success", "raw_output_ref": _f,
                        "output_tokens": 3,
                        "cost": {"prompt_tokens": 5,
                                 "total_tokens": 8},
                        "execution_id": "exec-host-1"}
        cls = {"gemini": pipe_live.GeminiDirectAdapter,
               "deepseek": pipe_live.DeepSeekDirectAdapter}.get(provider)
        if cls is None:
            raise ValueError(f"unknown live provider {provider!r}")
        kwargs = {"_generate": fake_generate, "usage_log": usage_log}
        if provider == "deepseek":
            kwargs.update({"now_fn": lambda: 1000.0,
                           "sleep_fn": lambda s: None})
        adapter = cls(**kwargs)
        result = adapter.execute(envelope)
        usage_lines = usage_log.read_text(
            encoding="utf-8").splitlines() if usage_log.exists() else []
        last = json.loads(usage_lines[-1]) if usage_lines else {}
        out = {"provider": provider,
               "artifact_text": result["artifact_text"],
               "model": result["response"]["model"],
               "usage": result["response"]["usage"],
               "usage_log_lines": len(usage_lines),
               "usage_status": last.get("status"),
               "calls": adapter.calls}
        return out, out
    if op.split(".")[0] in ("babel", "graphapp", "lowland", "chimney",
                            "exchange", "organeyes", "warroom"):
        # Night lane T rows 184-188/195-197/202-204/232.
        return lane_t_ops.run(op, inp, state_dir)
    if op.split(".")[0] in ("leadtime", "evidence", "fullsend",
                            "recovery"):
        # Night lane U rows 80/81/164/214 + 227 gate ops.
        return lane_u_ops.run(op, inp, state_dir)
    raise ValueError(f"unknown op {op!r}")


def receipt_hash(op: str, inp: dict, ok: bool, body) -> str:
    preimage = json.dumps({"op": op, "input": inp, "ok": ok, "body": body},
                          sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(preimage.encode()).hexdigest()


def dispatch(op: str, inp: dict, state_dir: Path) -> dict:
    if not isinstance(inp, dict):
        inp = {}
    try:
        # Row 227: startup recovery admission gate — torn state
        # logs / corrupt budget block every non-recovery op with a
        # receipted denial until recovery.reconcile repairs them.
        lane_u_ops.admission_gate(state_dir, op)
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
