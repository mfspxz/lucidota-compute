#!/usr/bin/env python3
"""
Burn engine — sustained parallel dispatch just under measured ceilings.

Lanes (hard ceilings enforced by the adapters' own RPM limiters):
  nvidia : ~37 RPM dispatch cadence -> 39 RPM token bucket (hard max)
  gemini : ~9 RPM dispatch cadence  -> 10 RPM token bucket (hard max)
  verify : local subprocess (cargo tests, pytest) — no quota, slow cadence
  locai  : local inference smoke via subprocess — seeded after probe evidence

Every task flows: queue.add -> governor.govern -> router execution ->
queue mark -> artifact in burn-outputs/ + Execution in executions.jsonl.
The ROUTER/GOVERNOR allocates; the burn engine only paces and feeds.

Campaign nvidia-production-001: production/verification/characterization
only. meaningless_quota_burn is FORBIDDEN — every call is real thesis work
(PL/CANON/INDY audit, test generation, contract review, doc writing) or
capability measurement. No secret rotation, no external publishes.

Standing burn directive (parent task, 2026-10-08): keep the gemini lane hot
at ~9 RPM. The governor's latency table (gov-1.1) ranks gemini-direct last
among free sources, so free-lane tasks are otherwise routed to the operator
(lucidota-agent) and cannot execute unattended. Every such case is executed
on the gemini adapter with a TRANSPARENT, auditable lane_override record in
the artifact (governor's actual choice preserved). No silent gaming of the
router: no fake required_capabilities, no characterizes_source smuggling.
"""
from __future__ import annotations

import sys
from pathlib import Path

CDIR = Path("/home/hatch/workspace/compute")

# Fold-file separation: the synthetic dispatch fold (engine actuals) lives in
# its own file. It MUST NOT share dispatch.py's supervision event log
# (dispatches.jsonl); two writers on one file crashed _fold_state() with
# KeyError on records lacking dispatch_id (fold-separation lane, trial 5).
DISPATCH_FOLD_PATH = CDIR / "dispatch-fold.jsonl"

# *** MUST BE FIRST: sys.path[0] is CDIR (script dir) and CDIR contains its
# own queue.py (the production queue). Any `import queue` — notably inside
# concurrent.futures.thread — would otherwise bind compute's queue.py and
# break ThreadPoolExecutor. Pin stdlib queue in sys.modules by absolute
# path BEFORE any other import, then load compute's queue.py as
# "compute_queue".
import sysconfig as _sysconfig
import importlib.util as _ilu
_stdlib = _sysconfig.get_path("stdlib")
_sqspec = _ilu.spec_from_file_location("queue", _stdlib + "/queue.py")
_sqmod = _ilu.module_from_spec(_sqspec)
sys.modules["queue"] = _sqmod
_sqspec.loader.exec_module(_sqmod)
del _sysconfig, _ilu, _stdlib, _sqspec, _sqmod

import json
import os
import re
import shlex
import signal
import subprocess
import threading
import time
import traceback
import urllib.request
from collections import deque
from concurrent.futures import ThreadPoolExecutor

import importlib.util as _ilu2

sys.path.insert(0, str(CDIR))
sys.path.insert(0, str(CDIR / "adapters"))

_qspec = _ilu2.spec_from_file_location("compute_queue", CDIR / "queue.py")
Q = _ilu2.module_from_spec(_qspec)
sys.modules["compute_queue"] = Q
_qspec.loader.exec_module(Q)
del _ilu2, _qspec

import governor as G
import router as R
import registry as reg
import budget as B

# PIPE-006: minimal pipeline mode (flag-guarded, additive). The pipeline
# modules are KEEP/NEW per SPEC/11-migration.md section 2; burn.py only
# gains the flag-guarded entry run_pipeline_cycle() -- no existing symbol
# is touched.
from pipeline import flags as _pflags
from pipeline import (allocate as _p_alloc, checks as _p_checks,
                      partition as _p_part, prompts as _p_prompts,
                      retry as _p_retry, worker as _p_worker,
                      workorder as _p_wo)
from pipeline import shadow as _p_shadow  # PIPE-010: shadow wiring (new)
from pipeline import synthetic_dispatch as _p_synth  # PIPE-010 trial-5: synthetic dispatch harness
from pipeline import dispatch as _p_dispatch  # PIPE-011: enforced canary gate

OUTDIR = CDIR / "burn-outputs"
STOPFILE = CDIR / "burn.STOP"
STATUSPATH = CDIR / "burn.STATUS.json"
LEDGER_PY = Path("/home/hatch/ledger/ledger.py")

# Just-under-ceiling dispatch cadences (seconds between dispatches).
GEMINI_CADENCE = 60.0 / 8.5   # ~8.5 RPM vs 10 RPM measured ceiling
                               # (headroom: pool jitter was tripping the bucket
                               #  at 9.0)
NVIDIA_CADENCE = 60.0 / 37   # ~37 RPM vs 39 RPM hard bucket
VERIFY_CADENCE = 150.0
SUPERVISOR_CADENCE = 300.0
NVIDIA_BAND_GUARD = 0.55     # pause nvidia lane above this band utilization

# PIPE-010 synthetic-dispatch harness (trial 5): deterministic completion
# for shadow trials. Trial 4 measured 0 provider completions
# (adapter-bucket rate limiting) so coverage was vacuous; this harness
# closes that methodology gap. Flag-gated, NEVER the default path: real
# dispatches are untouched unless PIPELINE_SYNTHETIC_DISPATCH=1.
def _synthetic_on() -> bool:
    """Read at call time, never cached (migration spec: flags uncached)."""
    return os.environ.get("PIPELINE_SYNTHETIC_DISPATCH", "") == "1"


def _synthetic_seed() -> int:
    try:
        return int(os.environ.get("PIPELINE_SYNTHETIC_SEED", "7") or 7)
    except ValueError:
        return 7


def _synthetic_cadence() -> float:
    try:
        return max(0.05, float(
            os.environ.get("PIPELINE_SYNTHETIC_CADENCE", "1.0") or 1.0))
    except ValueError:
        return 1.0

AI_ROUTER_KEY = "ai-router/ai-router-free@worker-2026-10-07"
AI_ROUTER_HEALTH = "https://ai-router.cutecity.workers.dev/health"

_lock = threading.Lock()
_stop = threading.Event()
_counts = {"nvidia_ok": 0, "nvidia_fail": 0, "gemini_ok": 0, "gemini_fail": 0,
           "verify_ok": 0, "verify_fail": 0, "overrides": 0, "blocked": 0,
           "rate_limited": 0}
_nvidia_paused = {"paused": False, "reason": ""}
_ai_router_live = {"live": None}
_locai_registered = {"done": False}


def log(msg: str) -> None:
    print(f"[{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}] {msg}",
          flush=True)


def ledger_note(action: str, detail: dict) -> None:
    try:
        entry = {"actor": "lucidota/burn-lane", "device": "vm",
                 "chat": "direct", "action": action, "detail": detail}
        subprocess.run([sys.executable, str(LEDGER_PY), json.dumps(entry)],
                       capture_output=True, timeout=30)
    except Exception as e:
        log(f"LEDGER-WARN {e}")


# ---------------------------------------------------------------- corpus

PL_SRC = Path("/home/hatch/workspace/proof-ledger/rs/src")
CANON_SRC = Path("/home/hatch/workspace/canon/src")
INDY_SRC = Path("/home/hatch/workspace/indy-reads/src")
WORK_ORDER = Path("/home/hatch/workspace/thesis-defense/WORK-ORDER-2026-10-08.md")
COMPUTE_CORE = [CDIR / f for f in
                ("router.py", "governor.py", "contracts.py", "queue.py",
                 "ledger.py", "budget.py", "dispatch.py")]

FN_RE = re.compile(r"^\s*(?:pub(?:\([^)]*\))?\s+)?fn\s+(\w+)", re.M)


def _fns(path: Path, cap: int) -> list[str]:
    try:
        src = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    seen, out = set(), []
    for m in FN_RE.finditer(src):
        name = m.group(1)
        if name not in seen and not name.startswith("_"):
            seen.add(name)
            out.append(name)
        if len(out) >= cap:
            break
    return out


def _src_excerpt(path: Path, cap: int) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")[:cap]
    except OSError:
        return ""


def _fn_src(path: Path, fn: str, cap: int = 2500) -> str:
    try:
        src = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    m = re.search(r"(?m)^\s*(?:pub(?:\([^)]*\))?\s+)?fn\s+" + re.escape(fn)
                  + r"\b", src)
    if not m:
        return src[:cap]
    return src[m.start():m.start() + cap]


AUDIT_RS = """You are a senior Rust auditor working on the LUCIDOTA proof-ledger (thesis-defense scope: CANON + proof-ledger + one proven Indy_Reads slice). Audit the following Rust source file.

FILE: {path}
```rust
{src}
```

Produce:
1. PUBLIC API TABLE: every `pub fn` / `pub struct` with a one-line contract (inputs, outputs, invariants).
2. EVIDENCE VIOLATIONS: any place where a claim could be recorded as PROVEN/verified without an evidence path. Cite line numbers.
3. PANIC SURFACES: every unwrap/expect/panic!/unreachable! outside #[cfg(test)], with severity (high/med/low) and a one-line fix.
4. TOP 3 RISKS: the three most consequential findings, each with a concrete remediation.

Be concrete. Cite line numbers. No flattery, no filler."""

TESTGEN_RS = """You are writing Rust unit tests for the LUCIDOTA proof-ledger crate (thesis: CANON + PL + proven Indy_Reads slice). Target: `{fn_name}` in FILE {path}.

Context (surrounding source):
```rust
{src}
```

Write 6 focused #[test] functions in a `#[cfg(test)] mod tests_{fn_name}` module:
- 3 happy-path / boundary tests, 2 error-path tests, 1 adversarial test (malformed input, hostile caller).
Tests must typecheck against the crate's existing items; use only std + crate items. Output ONLY the test module code, no prose."""

DOCS_RS = """Write concise Rust module-level documentation (`//!`) for FILE {path} in the LUCIDOTA proof-ledger. Source:
```rust
{src}
```
Cover: what the module owns, its invariants, and how it fits the receipt-envelope pipeline. Max 25 lines. Output only the doc comment."""

CHECKLIST = """Thesis-defense work order step: "{step}". Draft a completion-evidence checklist: for this step, what observable artifacts would prove SPECIFIED -> IMPLEMENTED -> DEPLOYED -> BEHAVIORALLY PROVEN -> REPRODUCIBLE? 8-12 checkboxes, each naming a concrete artifact or test command. No prose outside the checklist."""

CONTRACT_REVIEW = """You are reviewing the allocation machinery of the LUCIDOTA compute governor (file {path}, function `{fn_name}`). Source:
```python
{src}
```
Check: (1) does the implementation match its docstring contract exactly? (2) any fail-open paths (should be fail-closed)? (3) any nondeterminism (wall-clock reads, unordered iteration, randomness) in the decision path? List findings with line numbers, severity, and a one-line fix each. Be concrete."""

CROSS_REVIEW = """Compare these two Rust files from the LUCIDOTA proof-ledger for contract agreement: {a} and {b}.

--- {a} ---
```rust
{src_a}
```
--- {b} ---
```rust
{src_b}
```

Do their error types, envelope assumptions, and public-function contracts agree? List every mismatch with file + line references, severity, and which side should change. If they agree, say exactly what evidence shows agreement."""


def _thesis_steps() -> list[str]:
    try:
        text = WORK_ORDER.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    steps = re.findall(r"(?m)^##\s+(.+)$", text)
    return [s.strip()[:160] for s in steps if s.strip()][:60]


def build_corpus() -> dict[str, list[dict]]:
    """Deterministic base corpus. The generator cycles it with round variants."""
    nvidia, gemini = [], []
    pl_files = sorted(PL_SRC.glob("*.rs")) if PL_SRC.exists() else []
    canon_files = sorted(CANON_SRC.glob("*.rs")) if CANON_SRC.exists() else []
    indy_files = sorted(INDY_SRC.glob("*.rs"),
                        key=lambda p: p.stat().st_size if p.exists()
                        else 0, reverse=True)[:24] if INDY_SRC.exists() else []
    for path in pl_files + canon_files:
        src = _src_excerpt(path, 7000)
        if not src:
            continue
        nvidia.append({
            "kind": "audit_rs", "task_class": "debugging", "value": 0.80,
            "priority": "P2", "classification": "PRODUCTION",
            "objective": f"audit {path.name}: public API table, evidence "
                         f"violations, panic surfaces, top-3 risks",
            "required_artifact": f"burn audit report for {path}",
            "prompt": AUDIT_RS.format(path=str(path), src=src),
            "max_tokens": 2600,
            "purpose": "PL/CANON contract audit (thesis defense)",
            "campaign": "nvidia-production-001"})
        for fn in _fns(path, 6):
            nvidia.append({
                "kind": "testgen_rs", "task_class": "code_generation",
                "value": 0.75, "priority": "P2", "classification": "PRODUCTION",
                "objective": f"generate 6 unit tests for {fn} in {path.name}",
                "required_artifact": f"test module for {path.name}::{fn}",
                "prompt": TESTGEN_RS.format(
                    fn_name=fn, path=str(path),
                    src=_fn_src(path, fn)),
                "max_tokens": 2600,
                "purpose": "PL/CANON test generation (thesis defense)",
                "campaign": "nvidia-production-001"})
    for path in indy_files:
        src = _src_excerpt(path, 6000)
        if not src:
            continue
        nvidia.append({
            "kind": "audit_rs", "task_class": "debugging", "value": 0.72,
            "priority": "P2", "classification": "PRODUCTION",
            "objective": f"audit indy-reads {path.name}: API table, evidence "
                         f"violations, panic surfaces",
            "required_artifact": f"burn audit report for indy-reads/{path.name}",
            "prompt": AUDIT_RS.format(path=str(path), src=src),
            "max_tokens": 2600,
            "purpose": "Indy_Reads organelle audit (thesis defense)",
            "campaign": "nvidia-production-001"})
    for path in COMPUTE_CORE:
        for fn in _fns(path, 4):
            nvidia.append({
                "kind": "contract_review", "task_class": "reasoning",
                "value": 0.70, "priority": "P2", "classification": "PRODUCTION",
                "objective": f"contract review {path.name}::{fn}: docstring "
                             f"fidelity, fail-closed, determinism",
                "required_artifact": f"contract review {path.name}::{fn}",
                "prompt": CONTRACT_REVIEW.format(
                    path=str(path), fn_name=fn, src=_fn_src(path, fn)),
                "max_tokens": 2200,
                "purpose": "compute governor contract review",
                "campaign": "nvidia-production-001"})
    pairs = [(pl_files[i], pl_files[j])
             for i in range(len(pl_files)) for j in range(i + 1, len(pl_files))]
    for a, b in pairs[:6]:
        nvidia.append({
            "kind": "cross_review", "task_class": "reasoning", "value": 0.70,
            "priority": "P2", "classification": "PRODUCTION",
            "objective": f"cross-file contract agreement: {a.name} vs {b.name}",
            "required_artifact": f"agreement report {a.name} vs {b.name}",
            "prompt": CROSS_REVIEW.format(
                a=a.name, b=b.name,
                src_a=_src_excerpt(a, 3500), src_b=_src_excerpt(b, 3500)),
            "max_tokens": 2600,
            "purpose": "PL cross-file contract agreement",
            "campaign": "nvidia-production-001"})
    for path in pl_files + canon_files:
        src = _src_excerpt(path, 4000)
        if not src:
            continue
        gemini.append({
            "kind": "module_docs", "task_class": "inference", "value": 0.25,
            "priority": "P3", "classification": "PRODUCTION",
            "objective": f"write module-level //! docs for {path.name}",
            "required_artifact": f"module docs for {path.name}",
            "prompt": DOCS_RS.format(path=str(path), src=src),
            "max_tokens": 512, "purpose": "PL/CANON documentation"})
    for step in _thesis_steps():
        gemini.append({
            "kind": "checklist", "task_class": "inference", "value": 0.22,
            "priority": "P4", "classification": "PRODUCTION",
            "objective": f"completion-evidence checklist: {step[:80]}",
            "required_artifact": f"evidence checklist for work-order step",
            "prompt": CHECKLIST.format(step=step),
            "max_tokens": 512, "purpose": "thesis work-order evidence planning"})
    return {"nvidia": nvidia, "gemini": gemini}


ROUND_NOTES = {
    0: "",
    1: "\n\nROUND 2 — adversarial re-pass: assume the previous pass missed something. Focus on the single weakest claim and try to break it.",
    2: "\n\nROUND 3 — hardening pass: for every finding, propose the smallest deterministic (non-LLM) check that would catch it in CI.",
}


EFFICIENCY_DIRECTIVE = (
    "EFFICIENCY DIRECTIVE: keep internal reasoning under 300 tokens, then "
    "produce the COMPLETE deliverable. Do not truncate the deliverable.\n\n"
)


def _derive_spec(spec: dict, lane: str, rnd: int) -> dict:
    """Stamp one corpus spec exactly as the pacer would dispatch it.

    Pure function of (spec, lane, rnd): shared by Corpus.next and
    Corpus.peek so a peeked stream is byte-identical to what the pacer
    will actually generate -- including requeue double-stamping, which
    is a deterministic consequence of the base item's current content.
    """
    note = ROUND_NOTES.get(rnd % 3, "")
    prompt = spec["prompt"] + note
    if lane == "nvidia":
        # Reasoning models otherwise spend the whole token budget
        # thinking and emit nothing (measured 2026-10-08).
        prompt = EFFICIENCY_DIRECTIVE + prompt
    spec["prompt"] = prompt
    spec["round"] = rnd
    spec["input_size"] = max(64, len(spec["prompt"]) // 4)
    return spec


class Corpus:
    def __init__(self):
        self.base = build_corpus()
        self.idx = {"nvidia": 0, "gemini": 0}
        self.round = {"nvidia": 0, "gemini": 0}
        self.lock = threading.Lock()

    def _take_locked(self, lane: str):
        """Advance one step. Lock must be held.
        Returns (corpus_index, round, stamped spec)."""
        items = self.base[lane]
        if not items:
            raise RuntimeError(f"empty corpus lane {lane}")
        n = len(items)
        ci = self.idx[lane] % n
        ni = (self.idx[lane] + 1) % n
        nrnd = self.round[lane] + (1 if ni == 0 else 0)
        spec = _derive_spec(dict(items[ci]), lane, nrnd)
        self.idx[lane], self.round[lane] = ni, nrnd
        return ci, nrnd, spec

    def next(self, lane: str) -> dict:
        with self.lock:
            _, _, spec = self._take_locked(lane)
            return spec

    def peek(self, lane: str, k: int) -> list:
        """Next k specs the pacer would generate, WITHOUT advancing state.

        Pure read under the lock: byte-identical to the next k next()
        calls (same derivation, same order, same requeue-shifted base),
        zero side effects. The shadow planner uses this to put the
        pacer-generated dispatch stream inside the plan scope
        (PIPE-010 coverage fix): plans are evidence only, dispatch
        untouched.
        """
        with self.lock:
            items = self.base[lane]
            if not items:
                raise RuntimeError(f"empty corpus lane {lane}")
            n = len(items)
            i, rnd = self.idx[lane], self.round[lane]
            out = []
            for _ in range(max(0, int(k))):
                ci = i % n
                ni = (i + 1) % n
                nrnd = rnd + (1 if ni == 0 else 0)
                out.append((ci, nrnd,
                            _derive_spec(dict(items[ci]), lane, nrnd)))
                i, rnd = ni, nrnd
            return out


CORPUS = Corpus()

def _shq(s: str) -> str:
    return shlex.quote(s)


# ---------------------------------------------------------------- dispatch

_mark_batch: list[dict] = []  # fenced mark dicts (claimant required)
# WAVE7: burn claims its own rows at add time and marks fenced
# (claimant + version). Anonymous/tuple marks are refused by
# queue.mark_many; a queued burn row can also no longer be stolen
# by a concurrent drain between add and completion mark.
_BURN_CLAIMANT = f"burn-{os.getpid()}"
_claim_versions: dict[str, int] = {}


def _queue_add(spec: dict) -> dict:
    extra = {"purpose": spec["purpose"], "value": spec["value"],
             "burn_lane": spec.get("lane", ""), "burn_kind": spec["kind"],
             "burn_round": spec.get("round", 0)}
    if spec.get("campaign"):
        extra["campaign"] = spec["campaign"]
    with _lock:
        rec = Q.add(spec["objective"],
                    required_artifact=spec.get("required_artifact", ""),
                    priority=spec["priority"],
                    classification=spec["classification"],
                    task_class=spec["task_class"],
                    input_size=spec["input_size"], extra=extra)
        version = Q.claim(rec["task_id"], _BURN_CLAIMANT,
                          ttl_seconds=4 * 3600)
        if version is None:
            log(f"MARK-FENCED burn claim lost for {rec['task_id']}; "
                "completion mark will be refused")
        else:
            _claim_versions[rec["task_id"]] = version
            rec = {**rec, "status": "claimed", "version": version,
                   "claimed_by": _BURN_CLAIMANT}
        return rec


def _spec_queue_record(spec: dict, lane: str) -> dict:
    """Synthetic queue record for a peeked corpus spec.

    Mirrors _queue_add's field mapping exactly, minus task_id (minted
    only at real creation). Lets the shadow planner run the real
    govern_fn over pacer-stream candidates without creating queue rows
    or dispatching anything. Evidence only.
    """
    extra = {"purpose": spec["purpose"], "value": spec["value"],
             "burn_lane": lane, "burn_kind": spec["kind"],
             "burn_round": spec.get("round", 0)}
    if spec.get("campaign"):
        extra["campaign"] = spec["campaign"]
    return {"task_id": "", "objective": spec["objective"],
            "required_artifact": spec.get("required_artifact", ""),
            "priority": spec["priority"],
            "classification": spec["classification"],
            "task_class": spec["task_class"],
            "input_size": spec["input_size"], "extra": extra,
            "status": "queued"}


def _queue_mark(task_id: str, status: str, decision_hash: str = "") -> None:
    with _lock:
        version = _claim_versions.pop(task_id, None)
        if version is not None:
            # Keep the lease live across the batching delay; an
            # expired lease refuses the mark (queue WAVE7 fence).
            Q.renew_claim(task_id, _BURN_CLAIMANT, version,
                          ttl_seconds=4 * 3600)
        _mark_batch.append({"task_id": task_id, "status": status,
                            "decision_hash": decision_hash,
                            "claimant": _BURN_CLAIMANT,
                            "expected_version": version})
        if len(_mark_batch) >= 25:
            _flush_marks_locked()


def _flush_marks_locked() -> None:
    if not _mark_batch:
        return
    try:
        # WAVE5-3: locked batch mark; unlocked load+_save raced
        # concurrent producers/claims and lost rows.
        applied = Q.mark_many(list(_mark_batch))
        if applied < len(_mark_batch):
            # WAVE6 fencing refused stale marks (row claimed/reaped/
            # terminal since) — loud, never silently overwritten.
            log(f"MARK-FENCED {len(_mark_batch) - applied} of "
                f"{len(_mark_batch)} marks refused")
    except Exception as e:
        # Residual 32: retain the batch on flush failure — clearing
        # here silently lost every queued mark on a transient error.
        # mark_many is one locked atomic save, so a raise means the
        # batch did not land; the next flush retries it whole.
        log(f"MARK-FLUSH-WARN {e} (batch of {len(_mark_batch)} retained)")
        return
    _mark_batch.clear()


def _read_output(ex) -> str:
    ref = getattr(ex, "raw_output_ref", "") or ""
    if ref:
        try:
            return Path(ref).read_text(encoding="utf-8", errors="replace")
        except OSError:
            return ""
    return ""


def _verify(ex, output: str, task_kind: str) -> dict:
    if task_kind == "verify_cmd":
        passed = ex.status == "success"
        method = "unit_test"
    else:
        passed = ex.status == "success" and bool(output.strip())
        method = "output_present"
    return {"method": method, "passed": passed,
            "status": ex.status,
            "execution_id": getattr(ex, "execution_id", "")}


def _write_artifact(spec: dict, task_id: str, gov: dict, ex,
                    output: str, verification: dict,
                    lane: str, override: str = "") -> Path:
    day = time.strftime("%Y-%m-%d", time.gmtime())
    d = OUTDIR / day
    d.mkdir(parents=True, exist_ok=True)
    eid = getattr(ex, "execution_id", "no-exec")
    decision = gov.get("decision")
    receipt = gov.get("receipt") or {}
    excerpt = output[:3000]
    body = (
        f"# Burn execution {eid}\n\n"
        f"- ts: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\n"
        f"- lane: {lane}\n"
        f"- task_id: {task_id}\n"
        f"- kind: {spec['kind']} (round {spec.get('round', 0)})\n"
        f"- objective: {spec['objective']}\n"
        f"- task_class: {spec['task_class']} value: {spec['value']}\n"
        f"- governor_chosen: {getattr(decision, 'chosen_source', None)}\n"
        f"- strategy: {getattr(decision, 'strategy', '')}\n"
        f"- decision_hash: {receipt.get('decision_hash', '')}\n"
        f"- decision_reason: {getattr(decision, 'reason', '')[:300]}\n"
        f"- preference_outcome: {(gov.get('governance') or {}).get('preference_outcome', '')}\n"
        + (f"- LANE_OVERRIDE: {override}\n" if override else "")
        + f"- executed_on: {getattr(ex, 'source_id', '')}\n"
        f"- status: {getattr(ex, 'status', '')} latency_ms: {getattr(ex, 'latency_ms', '')}\n"
        f"- verification: {json.dumps(verification)}\n"
        f"- raw_output_ref: {getattr(ex, 'raw_output_ref', '')}\n\n"
        f"## Output excerpt\n\n{excerpt}\n")
    p = d / f"exec-{eid}.md"
    p.write_text(body, encoding="utf-8")
    return p


def _bump(key: str) -> None:
    with _lock:
        _counts[key] = _counts.get(key, 0) + 1


def _requeue_front(lane: str, spec: dict) -> None:
    # rate_limited: put the task back; the bucket gate is the authority.
    with CORPUS.lock:
        CORPUS.base[lane].insert(CORPUS.idx[lane], spec)
    _bump("rate_limited")


def dispatch_nvidia(spec: dict) -> None:
    """NVIDIA lane: governor allocates (evidence favors nvidia here);
    budget lock held across govern->execute (RT-C9)."""
    spec = dict(spec)
    spec["lane"] = "nvidia"
    rec = _queue_add(spec)
    tid = rec["task_id"]
    try:
        # Budget lock held across govern (+final re-check), NOT across the
        # slow network execute: serializing 48 workers on an fcntl would
        # collapse the lane. The supervisor's 55% band guard (below the
        # 60% hard band) covers the residual check->execute race.
        with B.budget_lock():
            gov = G.govern(Q.to_features(rec), proposer="burn-engine")
            decision = gov["decision"]
            if not decision.chosen_source:
                _queue_mark(tid, "blocked")
                _bump("blocked")
                log(f"nvidia-lane {tid}: NO_FEASIBLE_SOURCE")
                return
            ok, why = B.check(decision.chosen_source,
                              Q.to_features(rec))
            if not ok:
                _queue_mark(tid, "blocked")
                _bump("blocked")
                log(f"nvidia-lane {tid}: budget re-check refused: {why}")
                return
        payload = {"prompt": spec["prompt"],
                   "max_tokens": spec["max_tokens"],
                   "purpose": spec["purpose"],
                   "task_class": spec["task_class"]}
        try:
            res = R.execute_strategy(decision, payload)
        except R.OperatorDispatch:
            _queue_mark(tid, "blocked")
            _bump("blocked")
            log(f"nvidia-lane {tid}: operator dispatch (unexpected)")
            return
        ex = res["execution"]
        if ex.status == "rate_limited":
            _requeue_front("nvidia", spec)
            ra = (ex.error or {}).get("retry_after_s", 5)
            time.sleep(min(30, float(ra or 5)))
            return
        output = _read_output(ex)
        verification = _verify(ex, output, spec["kind"])
        _write_artifact(spec, tid, gov, ex, output, verification, "nvidia")
        _queue_mark(tid, "completed" if verification["passed"] else "failed",
                    (gov.get("receipt") or {}).get("decision_hash", ""))
        _bump("nvidia_ok" if verification["passed"] else "nvidia_fail")
    except Exception:
        _queue_mark(tid, "failed")
        _bump("nvidia_fail")
        log(f"nvidia-lane {tid} EXC\n{traceback.format_exc(limit=3)}")


def dispatch_gemini(spec: dict) -> None:
    """Gemini lane: every task passes queue+governor (decision recorded).
    Execution honors the governor's choice when executable; the operator
    choice (lucidota-agent) cannot run unattended, so the standing burn
    directive executes the gemini adapter with a transparent override."""
    spec = dict(spec)
    spec["lane"] = "gemini"
    rec = _queue_add(spec)
    tid = rec["task_id"]
    try:
        gov = G.govern(Q.to_features(rec), proposer="burn-engine",
                       preference="gemini-direct")
        decision = gov["decision"]
        if not decision.chosen_source:
            _queue_mark(tid, "blocked")
            _bump("blocked")
            return
        payload = {"prompt": spec["prompt"],
                   "max_tokens": spec["max_tokens"],
                   "model": "gemini-3.8-flash",
                   "purpose": spec["purpose"],
                   "task_class": spec["task_class"]}
        override = ""
        try:
            res = R.execute_strategy(decision, payload)
        except R.OperatorDispatch:
            import gemini as gad
            ex = gad.execute(model="gemini-3.8-flash", prompt=spec["prompt"],
                             max_tokens=spec["max_tokens"],
                             purpose=spec["purpose"],
                             task_class=spec["task_class"])
            override = (f"governor_chose={decision.chosen_source} "
                        f"(operator, unexecutable unattended); executed on "
                        f"gemini-direct per standing burn directive")
            _bump("overrides")
            res = {"execution": ex, "strategy": "single",
                   "verdict": "LANE_OVERRIDE"}
        ex = res["execution"]
        if ex.status == "rate_limited":
            _requeue_front("gemini", spec)
            ra = (ex.error or {}).get("retry_after_s", 7)
            time.sleep(min(30, float(ra or 7)))
            return
        output = _read_output(ex)
        verification = _verify(ex, output, spec["kind"])
        _write_artifact(spec, tid, gov, ex, output, verification, "gemini",
                        override)
        _queue_mark(tid, "completed" if verification["passed"] else "failed",
                    (gov.get("receipt") or {}).get("decision_hash", ""))
        _bump("gemini_ok" if verification["passed"] else "gemini_fail")
        if override:
            log(f"gemini-lane {tid}: override ({getattr(ex,'status','')})")
    except Exception:
        _queue_mark(tid, "failed")
        _bump("gemini_fail")
        log(f"gemini-lane {tid} EXC\n{traceback.format_exc(limit=3)}")


_synth_quota_box = {"q": None}


def _synth_quota():
    """One virtual quota pool per engine process (synthetic mode only)."""
    q = _synth_quota_box["q"]
    if q is None:
        try:
            limit = int(os.environ.get("PIPELINE_SYNTHETIC_QUOTA",
                                       "100000") or 100000)
        except ValueError:
            limit = 100000
        q = _p_synth.VirtualQuota(
            limit=limit, log_path=CDIR / "synthetic-usage.jsonl")
        _synth_quota_box["q"] = q
    return q


def _append_dispatch_fold(actual: dict) -> None:
    """Append one synthetic actual to the dispatch fold (engine-locked).

    Writes ONLY to DISPATCH_FOLD_PATH — never to dispatch.py's supervision
    event log (dispatches.jsonl). Fold-file separation is load-bearing:
    the supervision fold is keyed on dispatch_id and cannot fold foreign
    records.
    """
    with _lock:
        with open(DISPATCH_FOLD_PATH, "a",
                  encoding="utf-8") as fh:
            fh.write(json.dumps(actual, sort_keys=True) + "\n")


def dispatch_synthetic(spec: dict) -> None:
    """Synthetic lane: deterministic completion, 0 real provider calls.

    Runs ONLY under PIPELINE_SYNTHETIC_DISPATCH=1 (the pacer is only
    started in that mode). The fake provider completes every dispatch:
    virtual quota consumed, fold actual recorded with provider/ts/slot
    metadata, queue row marked completed. Never touches a real adapter
    or the network. spec["lane"] stays the corpus lane ("gemini") so
    the stream slot fingerprint matches the plan's stream scope."""
    spec = dict(spec)
    corpus_lane = "gemini"  # the pacer runs on the gemini corpus
    spec["lane"] = corpus_lane
    # PIPE-011 canary: plan-enforced dispatch on the canary scope.
    # Inert unless PIPELINE_MODE=enforced AND PIPELINE_CANARY_SCOPE is
    # set; refusals are sealed + counted, never silent. The gate reads
    # the latest plan for the window (built by _maybe_shadow_plan,
    # which also runs in enforced mode).
    if _pflags.mode() == _pflags.ENFORCED:
        _gate_slot = _p_shadow.slot_id_for(
            corpus_lane, int(spec.get("round", 0) or 0), spec)
        try:
            _p_dispatch.check(
                {"task_id": "", "slot_id": _gate_slot,
                 "lane": corpus_lane, "source": _p_synth.PROVIDER_ID},
                window_id=_shadow_window_id())
        except _p_dispatch.DispatchRefused as _exc:
            _bump("synthetic_refused")
            log(f"synthetic-lane gate REFUSED slot={_gate_slot} "
                f"{_exc.reason_code}")
            return
    rec = _queue_add(spec)
    tid = rec["task_id"]
    try:
        ad = _p_synth.SyntheticDispatchAdapter(
            seed=_synthetic_seed(), quota=_synth_quota(),
            usage_log=CDIR / "synthetic-usage.jsonl")
        actual = ad.complete_spec(spec, tid, corpus_lane)
        _append_dispatch_fold(actual)
        _queue_mark(tid, "completed")
        _bump("synthetic_ok")
    except _p_synth.SyntheticQuotaExceeded:
        _queue_mark(tid, "blocked")
        _bump("synthetic_quota")
        log(f"synthetic-lane {tid}: virtual quota exhausted")
    except Exception:
        _queue_mark(tid, "failed")
        _bump("synthetic_fail")
        log(f"synthetic-lane {tid} EXC\n{traceback.format_exc(limit=3)}")


VERIFY_CMDS = [
    {"cmd": ["cargo", "test", "-q"], "cwd": "/home/hatch/workspace/proof-ledger/rs",
     "timeout": 900, "label": "pl-cargo-test"},
    {"cmd": ["cargo", "test", "-q"], "cwd": "/home/hatch/workspace/canon",
     "timeout": 900, "label": "canon-cargo-test"},
    {"cmd": ["python3", "-m", "pytest", "governor_tests.py", "-q"],
     "cwd": str(CDIR), "timeout": 600, "label": "governor-tests"},
]
_verify_idx = {"i": 0}


def dispatch_verify() -> None:
    """Local verification lane: real test suites, zero quota."""
    with _lock:
        i = _verify_idx["i"] % len(VERIFY_CMDS)
        _verify_idx["i"] += 1
    vc = VERIFY_CMDS[i]
    spec = {"kind": "verify_cmd", "task_class": "code_execution",
            "value": 0.60, "priority": "P2", "classification": "VERIFICATION",
            "objective": f"run {vc['label']} (local verification)",
            "required_artifact": f"test results for {vc['label']}",
            "purpose": "thesis verification: run test suites",
            "input_size": 64, "lane": "verify",
            "extra_req": ["shell_execution"]}
    with _lock:
        rec = Q.add(spec["objective"],
                    required_artifact=spec["required_artifact"],
                    priority=spec["priority"],
                    classification=spec["classification"],
                    task_class=spec["task_class"], input_size=64,
                    extra={"purpose": spec["purpose"], "value": spec["value"],
                           "burn_lane": "verify", "burn_kind": "verify_cmd",
                           "required_capabilities": ["shell_execution"]})
    tid = rec["task_id"]
    try:
        gov = G.govern(Q.to_features(rec), proposer="burn-engine")
        decision = gov["decision"]
        if not decision.chosen_source:
            _queue_mark(tid, "blocked")
            _bump("blocked")
            return
        payload = {"command": ["bash", "-lc",
                                   "cd " + _shq(vc["cwd"]) + " && "
                                   + " ".join(_shq(c) for c in vc["cmd"])],
                   "timeout": vc["timeout"]}
        try:
            ex = R.execute(decision, payload)
        except R.OperatorDispatch:
            _queue_mark(tid, "blocked")
            _bump("blocked")
            return
        # run in the right cwd: subprocess adapter has no cwd param, wrap
        output = _read_output(ex)
        verification = _verify(ex, output, "verify_cmd")
        _write_artifact(spec, tid, gov, ex, output, verification, "verify")
        _queue_mark(tid, "completed" if verification["passed"] else "failed",
                    (gov.get("receipt") or {}).get("decision_hash", ""))
        _bump("verify_ok" if verification["passed"] else "verify_fail")
        log(f"verify {vc['label']}: {ex.status}")
    except Exception:
        _queue_mark(tid, "failed")
        _bump("verify_fail")
        log(f"verify-lane {tid} EXC\n{traceback.format_exc(limit=3)}")

# ---------------------------------------------------------------- supervisor

CF_URLS = {
    "ai-router": "https://ai-router.cutecity.workers.dev/health",
    "lucidota-exchange": "https://lucidota-exchange.cutecity.workers.dev/v1/health",
    "ctcc-router": "https://ctcc-router.cutecity.workers.dev/",
}


def _http_get(url: str, timeout: int = 20) -> tuple[bool, int, str]:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "burn-engine"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read(2000).decode("utf-8", errors="replace")
            return True, r.status, body[:200]
    except Exception as e:
        return False, 0, f"{type(e).__name__}: {str(e)[:120]}"


def cf_recheck() -> dict:
    out = {}
    for name, url in CF_URLS.items():
        ok, code, note = _http_get(url)
        out[name] = {"reachable": ok, "http": code, "note": note}
    return out


def ai_router_flip(cf: dict) -> str:
    """Flip ai-router-free ON only when live WITH measured caps.
    Otherwise deregister (seal-safe via reg.save)."""
    import ai_router as ar
    from contracts import (Authority, Capability, ComputeSource, Provenance,
                           SourceIdentity)
    health_ok = cf.get("ai-router", {}).get("reachable")
    if not health_ok:
        return _ai_router_set(False, "health unreachable")
    try:
        lanes = ar._health().get("lanes", {})
    except Exception as e:
        return _ai_router_set(False, f"health parse failed: {e}")
    # deterministic lane order; try keyless healthy lanes first
    ordered = sorted(lanes.items())
    probe_ok, lane_name, lat_ms, exec_id = False, "", 0, ""
    for name, l in ordered:
        model = l.get("model") or "openrouter/free"
        t0 = time.time()
        try:
            ex = ar.execute(prompt="Reply with exactly: alive",
                            model=model, max_tokens=8, timeout=60)
        except Exception:
            continue
        lat_ms = int((time.time() - t0) * 1000)
        if ex.status == "success" and _read_output(ex).strip():
            probe_ok, lane_name, exec_id = True, name, ex.execution_id
            break
    if not probe_ok:
        return _ai_router_set(False, "live but no lane completed the probe")
    # Measured caps: completion on the probed lane, evidence = exec id.
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    caps = {f"completion:lane:{lane_name}": Capability(
        name=f"completion:lane:{lane_name}", declared=None,
        measured={"http_200": True, "latency_ms": lat_ms},
        provenance=Provenance(
            source="empirical_probe", confidence=0.8,
            evidence_ref=exec_id,  # resolves iff execution succeeded
            verified_by="burn.ai_router_flip", verified_at=now),
        status="PROVEN")}
    src = ComputeSource(
        identity=SourceIdentity(
            source_id="ai-router-free", provider_id="ai-router",
            adapter_id="adapters.ai_router", version="worker-2026-10-07",
            endpoint="ai-router.cutecity.workers.dev",
            hardware="hosted (cloudflare worker)",
            runtime="openai-compatible failover router",
            availability_class="free-tier"),
        capabilities=caps,
        cost_dims={"money": 0.0, "unit": "router_call",
                   "quota": "per-lane rpm limits (measured on probe)"},
        authority=Authority(can_compute=True),
        reliability={"successful_execution_rate": "unknown",
                     "notes": f"burn probe {exec_id} lane {lane_name}"})
    key = reg.register(src)  # replaces row; re-seals
    return _ai_router_set(True, f"measured lane {lane_name} ({lat_ms}ms)")


def _ai_router_set(live: bool, reason: str) -> str:
    with _lock:
        prev = _ai_router_live["live"]
        _ai_router_live["live"] = live
    if live:
        msg = f"ai-router-free ON (measured): {reason}"
    else:
        if prev is not False:
            try:
                sources = reg.load()
                if AI_ROUTER_KEY in sources:
                    del sources[AI_ROUTER_KEY]
                    reg.save(sources)  # re-seals; change chained
                    msg = f"ai-router-free OFF (deregistered): {reason}"
                else:
                    msg = f"ai-router-free OFF (already absent): {reason}"
            except Exception as e:
                msg = f"ai-router-free OFF (deregister failed: {e}): {reason}"
        else:
            msg = f"ai-router-free stays OFF: {reason}"
    log(msg)
    return msg


LOCAI_CLI = Path("/home/hatch/workspace/local-ai/target/debug/locai-cli")
LOCAI_MODEL = Path("/home/hatch/workspace/local-ai/models/"
                   "qwen2.5-0.5b-instruct-q8_0.gguf")


def locai_assess() -> str:
    """Assess local models: register only with probe evidence, never
    declared caps. The subprocess adapter itself stays as-is (already
    PROVEN via its own probes: sleep/python/meminfo)."""
    with _lock:
        if _locai_registered["done"]:
            return "locai: already registered (probe evidence held)"
    if not LOCAI_CLI.exists():
        return "locai: no runner binary; no local-model source registered"
    if not LOCAI_MODEL.exists():
        return "locai: model file missing; no local-model source registered"
    prompt = ("<|im_start|>user\nReply with exactly: alive<|im_end|>\n"
              "<|im_start|>assistant\n")
    t0 = time.time()
    try:
        p = subprocess.run(
            [str(LOCAI_CLI), "infer", "--model", str(LOCAI_MODEL),
             "--prompt", prompt, "--max-tokens", "8"],
            capture_output=True, text=True, timeout=240,
            cwd=str(LOCAI_CLI.parent))
    except subprocess.TimeoutExpired:
        return "locai: probe timed out (240s); NOT registered"
    except Exception as e:
        return f"locai: probe failed ({e}); NOT registered"
    lat_ms = int((time.time() - t0) * 1000)
    out = (p.stdout or "").strip()
    err_tail = (p.stderr or "").strip().splitlines()[-1][:160] \
        if p.stderr else ""
    if p.returncode != 0 or not out:
        return (f"locai: probe rc={p.returncode} empty={not out} "
                f"stderr={err_tail}; NOT registered")
    # Probe succeeded -> register with MEASURED caps only.
    from ledger import record as ledger_record
    from contracts import (Authority, Capability, ComputeSource, Execution,
                           Provenance, SourceIdentity)
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    ex = Execution(source_id="local/locai-qwen2.5-0.5b", status="success",
                   configuration={"model": str(LOCAI_MODEL),
                                  "runner": str(LOCAI_CLI)},
                   latency_ms=lat_ms,
                   cost={"unit": "cpu_ms",
                         "cpu_ms": lat_ms})
    raw_dir = CDIR / "raw"
    raw_dir.mkdir(exist_ok=True)
    rp = raw_dir / f"{ex.execution_id}.txt"
    rp.write_text(out)
    ex.raw_output_ref = str(rp)
    ledger_record(ex)
    caps = {
        "completion:qwen2.5-0.5b-instruct": Capability(
            name="completion:qwen2.5-0.5b-instruct", declared=None,
            measured={"completed": True, "latency_ms": lat_ms,
                      "output_chars": len(out)},
            provenance=Provenance(
                source="empirical_probe", confidence=0.9,
                evidence_ref=ex.execution_id,
                verified_by="burn.locai_assess", verified_at=now),
            status="PROVEN"),
        "runner_present": Capability(
            name="runner_present", declared=None, measured=True,
            provenance=Provenance(
                source="empirical_probe", confidence=0.99,
                evidence_ref=str(LOCAI_CLI),
                verified_by="burn.locai_assess", verified_at=now),
            status="PROVEN"),
    }
    src = ComputeSource(
        identity=SourceIdentity(
            source_id="locai-qwen2.5-0.5b", provider_id="local",
            adapter_id="burn.locai_assess", version="locai-cli-debug",
            endpoint="localhost", hardware="local",
            runtime="locai-cli infer (pure Rust, airgapped)",
            availability_class="local"),
        capabilities=caps,
        cost_dims={"money": 0.0, "unit": "cpu_second",
                   "quota": "unlimited-local"},
        authority=Authority(can_compute=True),
        reliability={"successful_execution_rate": "unknown",
                     "notes": f"single probe {ex.execution_id}"})
    key = reg.register(src)
    with _lock:
        _locai_registered["done"] = True
    msg = (f"locai REGISTERED with probe evidence: {key} "
           f"(latency {lat_ms}ms, exec {ex.execution_id})")
    log(msg)
    return msg


def measured_rates(window_s: int = 60) -> dict:
    """Measured calls/min/source from executions.jsonl trailing window."""
    path = CDIR / "executions.jsonl"
    cutoff = time.time() - window_s
    rates: dict[str, int] = {}
    try:
        lines = path.read_text().splitlines()[-4000:]
    except OSError:
        return {}
    for line in lines:
        if not line.strip():
            continue
        try:
            e = json.loads(line)
        except Exception:
            continue
        ts = e.get("created_at") or e.get("ts") or ""
        try:
            t = time.mktime(time.strptime(ts[:19], "%Y-%m-%dT%H:%M:%S"))
        except Exception:
            continue
        if t >= cutoff and e.get("status") == "success":
            sid = str(e.get("source_id", "?")).split("/")[0]
            rates[sid] = rates.get(sid, 0) + 1
    scale = 60.0 / window_s
    return {k: round(v * scale, 2) for k, v in sorted(rates.items())}


def _init_nvidia_pause() -> None:
    """PIPE-010 hardening: close the startup guard-evasion race.

    _nvidia_paused used to initialize False, so the nvidia pacer fired
    real dispatches for ~30-60s before supervisor cycle 1 ran
    budget_guard() (4-6 calls per engine start on an already-tripped
    lane). Now the paused state initializes from persisted utilization
    (budget calls.jsonl via B.quota_state()) BEFORE preflight/pacers
    start. Fail-closed: any read failure, missing budget, or NaN ->
    utilization treated as 1.0 -> start paused. The pause threshold
    matches budget_guard() exactly (no resume hysteresis at startup;
    the guard re-evaluates every cycle).
    """
    try:
        u = B.quota_state().get("utilization", 1.0)
    except Exception:
        u = 1.0
    if not isinstance(u, (int, float)) or u != u:  # NaN guard
        u = 1.0
    with _lock:
        if u >= NVIDIA_BAND_GUARD:
            _nvidia_paused["paused"] = True
            _nvidia_paused["reason"] = (
                f"startup: persisted utilization {u:.3f} >= guard "
                f"{NVIDIA_BAND_GUARD}")
            log(f"BUDGET-GUARD: nvidia lane PAUSED at startup "
                f"({_nvidia_paused['reason']})")
        else:
            _nvidia_paused["paused"] = False
            _nvidia_paused["reason"] = ""


def budget_guard() -> None:
    qs = B.quota_state()
    u = qs.get("utilization", 1.0)
    with _lock:
        if u >= NVIDIA_BAND_GUARD and not _nvidia_paused["paused"]:
            _nvidia_paused["paused"] = True
            _nvidia_paused["reason"] = (
                f"band utilization {u:.3f} >= guard {NVIDIA_BAND_GUARD}")
            log(f"BUDGET-GUARD: nvidia lane PAUSED ({_nvidia_paused['reason']})")
        elif u < NVIDIA_BAND_GUARD - 0.05 and _nvidia_paused["paused"]:
            _nvidia_paused["paused"] = False
            _nvidia_paused["reason"] = ""
            log("BUDGET-GUARD: nvidia lane resumed")


def write_status(extra: dict | None = None) -> None:
    with _lock:
        snap = dict(_counts)
        paused = dict(_nvidia_paused)
        live = _ai_router_live["live"]
    try:
        pending = len(Q.pending())
    except Exception:
        pending = -1
    st = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
          "rpm_60s": measured_rates(60), "counts": snap,
          "nvidia_paused": paused, "ai_router_live": live,
          "queue_pending": pending}
    if extra:
        st.update(extra)
    STATUSPATH.write_text(json.dumps(st, indent=1))


def supervisor_cycle(n: int) -> None:
    log(f"--- supervisor cycle {n} ---")
    cf = cf_recheck()
    log("cloudflare: " + "; ".join(
        f"{k}={'UP' if v['reachable'] else 'DOWN'}({v['http']})"
        for k, v in cf.items()))
    ai_msg = ai_router_flip(cf)
    locai_msg = locai_assess()
    budget_guard()
    rates = measured_rates(60)
    with _lock:
        snap = dict(_counts)
        paused = _nvidia_paused["paused"]
    log(f"rates/60s: {rates} counts: {snap} nvidia_paused={paused}")
    write_status({"cycle": n, "cloudflare": cf})
    with _lock:
        _flush_marks_locked()
    ledger_note("burn-cycle", {
        "cycle": n, "cloudflare": {k: v["reachable"] for k, v in cf.items()},
        "ai_router": ai_msg, "locai": locai_msg,
        "rpm_60s": rates, "counts": snap, "nvidia_paused": paused})
    # PIPE-010: shadow plan per cycle (evidence only; dispatch untouched).
    _maybe_shadow_plan(n)


# ---------------------------------------------------------------- shadow
# PIPE-010 -- shadow wiring (SPEC/11-migration.md section 4 Phase 1).
# In PIPELINE_MODE=shadow the allocator builds one allocation plan per
# supervisor cycle from queue state + quota observation + governor
# decisions. Plans are evidence only: dispatch is untouched, 0 provider
# calls by construction (local reads + local deterministic routing;
# the pipeline's own QuotaCoordinator holds the shadow reservations --
# the real adapter RPM buckets are never acquired).

def _shadow_window_id() -> str:
    return os.environ.get("PIPELINE_WINDOW_ID", "").strip()


def _shadow_quota_observation() -> dict:
    """Read-only quota observation. Observes, never acquires."""
    with _lock:
        paused = _nvidia_paused["paused"]
    try:
        used = B.used_calls()
    except Exception:
        used = -1
    try:
        rem = B.remaining_estimate()
    except Exception:
        rem = -1
    return {"nvidia_paused": paused,
            "budget_used_calls": used,
            "budget_remaining_est": rem,
            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}


def _shadow_govern(proposal: dict) -> dict:
    """govern_fn adapter for shadow plans: the real G.govern over the
    queue record carried in the proposal. Fail-closed: any problem
    denies the allocation (recorded as a refusal, never silent)."""
    rec = proposal.get("queue_record") or {}
    try:
        d = G.govern(Q.to_features(rec), proposer="shadow")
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


def _shadow_pacer_candidates() -> list:
    """Peek the pacer stream for the shadow plan's scope.

    Evidence only: pure reads (Corpus.peek), no dispatch, no queue
    rows. Gated lanes (nvidia paused) are skipped -- their stream will
    not dispatch, so planning it would only manufacture
    PLAN_UNEXECUTED noise. Part of the PIPE-010 coverage fix: the
    allocator's plan scope must cover the engine's actual dispatch
    candidate set, not just the backlog top-32.
    """
    cands: list = []
    for lane in ("nvidia", "gemini"):
        if lane == "nvidia":
            with _lock:
                if _nvidia_paused["paused"]:
                    continue
        try:
            peeked = CORPUS.peek(lane, _p_shadow.SHADOW_STREAM_PEEK)
        except Exception as exc:
            log(f"shadow peek {lane} EXC: {exc}")
            continue
        for cidx, rnd, spec in peeked:
            slot = _p_shadow.slot_id_for(lane, rnd, spec)
            cands.append({"lane": lane, "corpus_index": cidx,
                          "round": rnd, "spec": spec, "slot_id": slot,
                          "queue_record": _spec_queue_record(spec, lane)})
    return cands


def _maybe_shadow_plan(cycle: int) -> None:
    """Build one shadow plan per cycle + compare the previous plan.
    Never raises into the engine: a shadow failure is logged, the cycle
    continues on the legacy path."""
    if _pflags.mode() not in (_pflags.SHADOW, _pflags.ENFORCED) \
            or _pflags.killed():
        return
    try:
        wid = _shadow_window_id()
        plan = _p_shadow.build_shadow_plan(
            queue_records=Q.pending(),
            # Full _load() snapshot as the "created after plan time"
            # known set: pending() is a status-filtered subset and a
            # pending-only known set misclassifies pre-trial terminal
            # tasks as new dispatches (trial-4 measurement defect).
            snapshot_records=Q._load(),
            pacer_candidates=_shadow_pacer_candidates(),
            quota_observation=_shadow_quota_observation(),
            govern_fn=_shadow_govern,
            cycle=cycle, window_id=wid)
        log(f"shadow: plan {plan['plan_id']} "
            f"alloc={len(plan['allocations'])} "
            f"stream={len(plan['stream_scope']['slots'])} "
            f"refusals={len(plan['refusals'])} "
            f"crashes={plan['allocator_crashes']}")
        prev = _p_shadow.latest_plan(window_id=wid, before_cycle=cycle)
        if prev is not None:
            cur = Q._load()
            if _synthetic_on():
                # Synthetic mode: actuals come from the dispatch fold,
                # which carries provider/ts/slot metadata (ORDER_DIFF
                # and PROVIDER_DIFF become exercisable); the
                # queue-transition readers are metadata-silent by
                # design and stay the default elsewhere.
                actuals, _skipped = _p_shadow.actuals_from_dispatch_fold(
                    since_ts=prev.get("ts", ""))
            else:
                actuals = _p_shadow.actuals_from_queue(prev, cur)
                actuals.extend(_p_shadow.actuals_new_tasks(prev, cur))
            rcpts = _p_shadow.compare_shadow(
                plan=prev, actual_dispatches=actuals,
                window_id=wid, cycle=prev.get("cycle"))
            log(f"shadow: compared plan {prev['plan_id']}: "
                f"{len(rcpts)} receipts")
    except Exception:
        log(f"shadow plan EXC (cycle {cycle} continues)\n"
            f"{traceback.format_exc(limit=2)}")


# ---------------------------------------------------------------- pacers

def _pacer(name: str, cadence: float, fn, lane: str,
           pool: ThreadPoolExecutor | None, gate=None) -> None:
    """Pacer tick. pool=None -> synchronous execution in the pacer thread
    (used for the gemini lane: strict spacing, no pool-burst decoupling)."""
    log(f"pacer {name} start (cadence {cadence:.2f}s, "
        f"{'pooled' if pool else 'synchronous'})")
    while not _stop.is_set():
        if STOPFILE.exists():
            _stop.set()
            break
        if _pflags.killed():
            # PIPE-011: PIPELINE_KILL halts dispatch promptly on every
            # lane (kill-switch = immediate off-semantics, per the flags
            # contract). The supervisor cycle continues on the legacy
            # path; the pacer thread exits.
            log(f"pacer {name}: PIPELINE_KILL observed -- dispatch halted")
            break
        t0 = time.time()
        try:
            if gate is not None and gate():
                time.sleep(2)
                continue
            spec = CORPUS.next(lane)
            if pool is None:
                fn(spec)  # synchronous: spacing enforced by the tick
            else:
                pool.submit(fn, spec)
        except Exception:
            log(f"pacer {name} EXC\n{traceback.format_exc(limit=2)}")
        dt = time.time() - t0
        _stop.wait(max(0.0, cadence - dt))
    log(f"pacer {name} stop")


def _nvidia_gate() -> bool:
    with _lock:
        return _nvidia_paused["paused"]


def preflight() -> None:
    if _synthetic_on():
        # Synthetic mode: no real adapters exist to smoke-check, and the
        # fake provider needs no preflight. Skipping avoids spending real
        # quota/buckets the trial is designed to bypass.
        log("preflight: synthetic mode -- real smoke checks skipped")
        return
    log("preflight: adapter smoke checks")
    try:
        import gemini_rpm, nvidia_rpm
        log(f"buckets: gemini={gemini_rpm.peek()} nvidia={nvidia_rpm.peek()}")
    except Exception as e:
        log(f"bucket peek failed: {e}")
    try:
        import gemini as gad
        ex = gad.execute(prompt="Reply with exactly: ok", max_tokens=8,
                         purpose="burn-engine preflight", task_class="inference")
        log(f"gemini preflight: {ex.status} "
            f"{_read_output(ex).strip()[:40]}")
    except Exception as e:
        log(f"gemini preflight EXC: {e}")
    with _lock:
        _nv_paused_at_start = _nvidia_paused["paused"]
    if _nv_paused_at_start:
        # PIPE-010 hardening: the lane is paused from persisted
        # utilization -- a smoke check would spend the budget the guard
        # is protecting. Skip it; the guard re-evaluates every cycle.
        log("nvidia preflight skipped: lane paused at startup")
    else:
        try:
            import nvidia as nad
            # Preflight through the same model the router selects (best
            # effective quality). gpt-oss-20b currently returns null content.
            ex = nad.execute("nvidia/nemotron-3-super-120b-a12b",
                             "Reply with exactly: ok",
                             max_tokens=64, purpose="burn-engine preflight",
                             task_class="inference", timeout=150)
            log(f"nvidia preflight: {ex.status} "
                f"{_read_output(ex).strip()[:40]}")
        except Exception as e:
            log(f"nvidia preflight EXC: {e}")


# ---------------------------------------------------------------- pipeline mode (PIPE-006)

PIPELINE_WORKORDER_ENV = "PIPELINE_WORKORDER"
# Bounded Repeat: structural waves only, never a timer loop.
_PIPELINE_MAX_WAVES = 25


class PipelineWorkorderError(ValueError):
    """Malformed or invalid pipeline work order: fail-closed, never guessed."""


class _PipelineDryRunAdapter:
    """Deterministic local worker backend for pipeline mode. Zero provider
    calls: each unit produces a fixed-shape synthetic artifact. Real
    execution backends land when enforced mode leaves the dry-run stage."""

    def __init__(self):
        self.calls: list[dict] = []

    def execute(self, envelope: dict) -> dict:
        self.calls.append(envelope)
        tier = envelope.get("tier", "?")
        eid = str(envelope.get("envelope_id") or "?")
        return {
            "artifact_text": (
                "pipeline dry-run artifact\n"
                f"tier={tier}\nenvelope_id={eid}\n"),
            "response": None,
            "elapsed_seconds": 0,
        }


def _pipeline_workorder_path() -> Path:
    raw = os.environ.get(PIPELINE_WORKORDER_ENV, "").strip()
    return Path(raw) if raw else CDIR / "pipeline-workorder.txt"


def _pipeline_dryrun_governor(proposal: dict) -> dict:
    """Fail-closed stub for dry-run pipeline cycles: allows, but the receipt
    names the dry-run so nobody mistakes it for a real governor verdict."""
    tid = str(proposal.get("task_id", ""))
    return {
        "allowed": True,
        "governor_receipt_ref": "gov-pipeline-dryrun-" + tid[-12:],
        "reason_code": "dry-run",
    }


def run_pipeline_cycle(workorder_path=None, *, adapter=None, govern_fn=None,
                       dispatch_client=None, run_dir=None,
                       now_fn=None) -> dict:
    """Minimal pipeline mode entry (PIPE-006).

    Loop: Partition -> Group -> tiered Assign -> Schedule -> tiered Workers
    -> Record -> checks -> retry -> Repeat, using the committed pipeline
    modules (workorder, partition, allocate, checks, worker, prompts, retry).
    This is the ONE pipeline entry point: no second driver loop.

    Called ONLY when PIPELINE_MODE=enforced (SPEC/11-migration.md section 3).
    In any other mode, or when PIPELINE_KILL is set, this is a no-op
    returning the legacy path: the burn engine continues exactly as today.
    """
    flag_state = {"mode": _pflags.mode(), "killed": _pflags.killed(),
                  "source": "env"}
    if not _pflags.enabled():
        return {"path": "legacy", "flags": flag_state}

    wopath = Path(workorder_path) if workorder_path else \
        _pipeline_workorder_path()
    try:
        text = wopath.read_text(encoding="utf-8")
    except OSError as e:
        log(f"pipeline: workorder unreadable {wopath}: {e}; legacy path")
        return {"path": "legacy", "flags": flag_state,
                "error": f"workorder unreadable: {e}"}

    run_id = "pipe-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    rundir = Path(run_dir) if run_dir else CDIR / "pipeline-runs" / run_id
    adapter = adapter or _PipelineDryRunAdapter()
    govern_fn = govern_fn or _pipeline_dryrun_governor

    # ---- Prompts / Partition / Group -----------------------------------
    pw, errors = _p_wo.parse_workorder(text, created_by="burn-pipeline")
    if pw is None:
        raise PipelineWorkorderError("; ".join(errors))
    valid, verrs = _p_wo.validate_parsed(pw)
    if not valid:
        raise PipelineWorkorderError("; ".join(verrs))
    pw_dict = pw.to_dict()
    t3_units = _p_part.partition_checklist(pw_dict)
    t2_bundles = _p_part.group_related(pw_dict, t3_units)

    version, _ = _p_prompts.pin(_p_prompts.DEFAULT_PROMPT_ID)
    prompt_text = _p_prompts.get(_p_prompts.DEFAULT_PROMPT_ID, version)

    def _stamp(env: dict, aid: str) -> dict:
        # The allocator's assignment contract needs assignment_id; the
        # worker envelopes key on unit_ref/bundle_ref/kit_ref instead.
        # The driver mints deterministic assignment ids (one per envelope).
        env = dict(env)
        env.setdefault("assignment_id", aid)
        return env

    t3_envs = [_stamp(_p_worker.t3_envelope(u, prompt_text),
                      f"was-{run_id}-{u['unit_id']}")
               for u in t3_units]
    t2_envs = [_stamp(_p_worker.t2_envelope(b, {}, prompt_text),
                      f"was-{run_id}-{b['bundle_id']}")
               for b in t2_bundles]

    # ---- tiered Assign --------------------------------------------------
    coord = _p_alloc.QuotaCoordinator(log_path=rundir / "quota.jsonl")
    refusals: list = []
    allocs = _p_alloc.assign_tiered(
        t3_envs, t2_envs, None, coord.snapshot(),
        govern_fn=govern_fn, coordinator=coord, refusals_out=refusals)
    t2_allocs = [a for a in allocs if a["tier"] == 2]

    by_assignment = {e["assignment_id"]: (3, u)
                     for e, u in zip(t3_envs, t3_units)}
    by_assignment.update({e["assignment_id"]: (2, b)
                          for e, b in zip(t2_envs, t2_bundles)})

    terminal: dict = {}      # result-ref -> check-result dict
    unit_text: dict = {}     # unit_id/bundle_id -> artifact text
    ev_by_ref: dict = {}     # unit_id/bundle_id -> artifact sha256
    checks_out: dict = {}    # task_id -> check-result dict
    attempts: dict = {}      # task_id -> attempt count
    counts = {"waves": 0, "attempts": 0, "passed": 0, "failed": 0,
              "retried": 0, "dead_letter": 0, "blocked": 0,
              "refusals": len(refusals)}

    def _failure_class(attempt) -> str:
        reason = (attempt.receipt or {}).get("failure_reason") or ""
        if reason.startswith("timeout:"):
            return "RETRYABLE"
        if reason.startswith(("response_rejected:", "adapter_malformed:")):
            return "PERMANENT"
        return "RETRYABLE"

    def _check_result(tier: int, alloc: dict, src: dict, text: str):
        """Deterministic per-tier check ops (PIPE-007 modules)."""
        task_id = alloc["task_id"]
        if tier == 3:
            res = _p_checks.check_t3_completion(
                {"task_id": task_id, "tier": 3, "item_id": src["unit_id"],
                 "completion_condition":
                 {"required_fields": ["content", "item_id"]}},
                {"task_id": task_id, "item_id": src["unit_id"],
                 "content": text})
            return res, src["unit_id"]
        if tier == 2:
            refs = list(src["t3_result_refs"])
            arts = [{"task_id": task_id, "item_id": r,
                     "content": unit_text.get(r, "")} for r in refs]
            res = _p_checks.check_t2_consistency(
                {"task_id": task_id, "item_ids": refs, "comparisons": []},
                arts)
            return res, src["bundle_id"]
        # tier 1: coherence over T2 check refs + per-item evidence
        full = src["context_scope"]["full_checklist"]
        nsha: dict = {}
        for u in t3_units:
            s = ev_by_ref.get(u["unit_id"])
            if s:
                nsha.setdefault(u["goal_n"], []).append(s)
        for b in t2_bundles:
            s = ev_by_ref.get(b["bundle_id"])
            if s:
                for n in b["goal_ns"]:
                    nsha.setdefault(n, []).append(s)
        ev_item = {}
        for item in full:
            n = int(str(item).split(":", 1)[0])
            ev_item[item] = nsha.get(n, [])
        t2_refs = []
        for a in t2_allocs:
            cr = checks_out.get(a["task_id"])
            if cr is None:
                continue
            t2_refs.append({"check_id": cr["task_id"],
                            "outcome": "pass" if cr["pass"] else "fail"})
        res = _p_checks.check_t1_coherence(
            {"task_id": task_id, "tier2_refs": t2_refs,
             "evidence_per_item": ev_item, "checklist": full,
             "acceptance": {}},
            {"task_id": task_id, "content": text})
        return res, "t1:" + task_id

    def _run_waves(pool: list) -> None:
        """Schedule -> tiered Workers -> Record -> checks -> retry -> Repeat
        until the pool drains or the wave bound is hit."""
        pool = list(pool)
        while pool and counts["waves"] < _PIPELINE_MAX_WAVES:
            counts["waves"] += 1
            ready = _p_alloc.schedule_order(pool, terminal)
            if not ready:
                log("pipeline: structurally stuck "
                    f"({len(pool)} allocations unschedulable)")
                break
            progressed = False
            for alloc in ready:
                task_id = alloc["task_id"]
                tier, src = by_assignment[alloc["unit_ref"]]
                if tier == 2 and not all(
                        r in terminal for r in src.get("t3_result_refs", [])):
                    # Documented structural gap (see demo_e2e_test.py note):
                    # schedule_order reads the canonical tier3_result_refs
                    # key, but worker envelopes carry the batch t3_result_refs
                    # shorthand, so T2 is not gated there. The driver holds
                    # T2 until the T3 results it consumes are terminal.
                    continue
                progressed = True
                n = attempts.get(task_id, 0)
                attempt = _p_worker.run_unit(
                    alloc["assignment"], alloc, adapter, attempt_index=n,
                    artifact_dir=rundir / "artifacts",
                    dispatch_client=dispatch_client, now_fn=now_fn)
                attempts[task_id] = n + 1
                counts["attempts"] += 1
                fclass = _failure_class(attempt)
                passed = False
                if attempt.terminal_state == "completed":
                    text = Path(attempt.artifact_ref).read_text(
                        encoding="utf-8")
                    ref = ("t1:" + task_id if tier == 1 else
                           src["unit_id"] if tier == 3 else src["bundle_id"])
                    unit_text[ref] = text
                    ev_by_ref[ref] = ((attempt.receipt or {})
                                      .get("artifact_sha256") or "")
                    res, term_ref = _check_result(tier, alloc, src, text)
                    checks_out[task_id] = res.to_dict()
                    if res.passed is True:
                        passed = True
                        terminal[term_ref] = res.to_dict()
                        counts["passed"] += 1
                    else:
                        fclass = "VERIFICATION_FAILURE"
                        counts["failed"] += 1
                else:
                    counts["failed"] += 1
                if passed:
                    pool = [a for a in pool if a["task_id"] != task_id]
                    continue
                action = _p_retry.next_action(fclass, n + 1, tier)
                if action == "retry_at_tail":
                    counts["retried"] += 1
                    bo = _p_retry.backoff_for(fclass, n + 1, tier)
                    # Dry-run cycles never sleep: real pacing belongs to the
                    # burn pacers and quota buckets, not the retry table.
                    log(f"pipeline: {task_id} t{tier} {fclass} -> retry "
                        f"(backoff {bo}s skipped: dry-run)")
                    continue  # stays in pool; schedule_order re-releases
                pool = [a for a in pool if a["task_id"] != task_id]
                if action == "dead_letter":
                    counts["dead_letter"] += 1
                    _p_retry.write_dead_letter(
                        task_id, tier, fclass, n + 1,
                        reason=f"pipeline exhausted: {fclass}",
                        path=rundir / "dead-letter.jsonl")
                else:  # blocked / failed: terminal, recorded, never silent
                    counts["blocked" if action == "blocked"
                           else "failed"] += 1
                    log(f"pipeline: {task_id} t{tier} {fclass} -> {action}")
            if not progressed:
                log("pipeline: wave made no progress; "
                    f"{len(pool)} allocations pending")
                break

    _run_waves(list(allocs))

    # ---- Tier 1: assembled from real T2 evidence, then run ----------------
    t2_evidence = [ev_by_ref[b["bundle_id"]] for b in t2_bundles
                   if ev_by_ref.get(b["bundle_id"])]
    if t2_bundles and len(t2_evidence) == len(t2_bundles):
        kit = _p_alloc.assemble_t1_kit(
            pw_dict, [b["bundle_id"] for b in t2_bundles], t2_evidence,
            specs_ref="sha256:" + _p_checks.content_hash(text),
            constraints_ref="sha256:" + _p_checks.content_hash(
                pw_dict.get("development_rules") or []),
            run_id=run_id)
        t1_env = _stamp(_p_worker.t1_envelope(kit, prompt_text),
                        kit["assignment_id"])
        t1_allocs = _p_alloc.assign_tiered(
            [], [], t1_env, coord.snapshot(),
            govern_fn=govern_fn, coordinator=coord, refusals_out=refusals)
        counts["refusals"] = len(refusals)
        for a in t1_allocs:
            by_assignment[a["unit_ref"]] = (1, kit)
        _run_waves(t1_allocs)

    # ---- Record -----------------------------------------------------------
    receipt = {
        "schema": "lucidota-pipeline/1#cycle-receipt",
        "run_id": run_id,
        "workorder": str(wopath),
        "flags": flag_state,
        "partition": {"t3_units": len(t3_units),
                      "t2_bundles": len(t2_bundles)},
        "counts": counts,
        "refusals": refusals,
        "terminal_refs": sorted(terminal),
        "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    rundir.mkdir(parents=True, exist_ok=True)
    (rundir / "cycle-receipt.json").write_text(
        json.dumps(receipt, indent=1), encoding="utf-8")
    ledger_note("pipeline-cycle", {"run_id": run_id, "flags": flag_state,
                                   "counts": counts,
                                   "receipt": str(rundir)})
    log(f"pipeline: cycle {run_id} done counts={counts}")
    return {"path": "pipeline", "flags": flag_state, "run_id": run_id,
            "receipt": receipt}


def main() -> None:
    # PIPE-006: PIPELINE_MODE=enforced runs the minimal pipeline loop INSTEAD
    # of the legacy pacers (the one pipeline entry point -- no second driver
    # loop). Any other mode/kill: run_pipeline_cycle() is a no-op returning
    # the legacy path, and the engine continues exactly as before.
    cycle = run_pipeline_cycle()
    if cycle["path"] == "pipeline":
        return
    # SIGTERM hardening (wave-41, from wave-40 burn-death-investigation next_gap):
    # the 04:03Z incident was a VM reboot that SIGTERM/SIGKILLed the engine
    # mid-loop, and since main() caught only KeyboardInterrupt the death left
    # no shutdown line, no traceback, no burn-stop ledger entry (6 of 7 starts
    # lack a matching "stopped" line). A SIGTERM handler now sets _stop so the
    # main loop exits through the normal finally path: graceful pool shutdown,
    # write_status, "BURN ENGINE stopped" log line, and a burn-stop ledger
    # entry. SIGKILL is uncatchable by definition — that stays an honest
    # infrastructure limit.
    def _on_sigterm(signum, frame):
        log(f"signal {signum} (SIGTERM) received — graceful shutdown")
        _stop.set()

    signal.signal(signal.SIGTERM, _on_sigterm)
    log("BURN ENGINE starting")
    log(f"corpus: nvidia={len(CORPUS.base['nvidia'])} "
        f"gemini={len(CORPUS.base['gemini'])}")
    ledger_note("burn-start", {
        "corpus": {k: len(v) for k, v in CORPUS.base.items()},
        "cadence": {"gemini_s": GEMINI_CADENCE, "nvidia_s": NVIDIA_CADENCE}})
    # PIPE-010 hardening: seed the nvidia pause state from persisted
    # utilization BEFORE preflight/pacers start (closes the startup
    # guard-evasion race). Fail-closed: unknown utilization -> paused.
    _init_nvidia_pause()
    preflight()
    nvidia_pool = ThreadPoolExecutor(max_workers=48,
                                     thread_name_prefix="nv")
    # Gemini lane is synchronous (pool=None): the acquire-per-task happens
    # in the pacer thread itself, so dispatches can never bunch up the way
    # a pool decouples submission from execution.
    if _synthetic_on():
        # Trial-5 harness: ONE pacer on the gemini corpus dispatches
        # through the fake provider; the real lanes stay down so no
        # real provider call can happen in this mode.
        log("synthetic dispatch mode: real lanes down, fake provider up")
        threads = [
            threading.Thread(target=_pacer,
                             args=("synthetic", _synthetic_cadence(),
                                   dispatch_synthetic, "gemini", None, None),
                             daemon=True),
        ]
    else:
        threads = [
            threading.Thread(target=_pacer,
                             args=("nvidia", NVIDIA_CADENCE, dispatch_nvidia,
                                   "nvidia", nvidia_pool, _nvidia_gate),
                             daemon=True),
            threading.Thread(target=_pacer,
                             args=("gemini", GEMINI_CADENCE, dispatch_gemini,
                                   "gemini", None, None),
                             daemon=True),
        ]
    for t in threads:
        t.start()
    cycle = 0
    try:
        while not _stop.is_set():
            if STOPFILE.exists():
                break
            cycle += 1
            supervisor_cycle(cycle)
            # verify lane tick (slow, local)
            try:
                dispatch_verify()
            except Exception:
                log(f"verify tick EXC\n{traceback.format_exc(limit=2)}")
            _stop.wait(SUPERVISOR_CADENCE)
    except KeyboardInterrupt:
        pass
    finally:
        _stop.set()
        with _lock:
            _flush_marks_locked()
        nvidia_pool.shutdown(wait=False, cancel_futures=True)
        write_status({"shutdown": True})
        with _lock:
            snap = dict(_counts)
        ledger_note("burn-stop", {"counts": snap, "cycles": cycle})
        log(f"BURN ENGINE stopped counts={snap}")


if __name__ == "__main__":
    main()
