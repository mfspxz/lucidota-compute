"""
NVIDIA adapter — the first compute source under the microscope.

Provider-specific behavior lives HERE, not in the core protocol.
Wraps ~/workspace/nvidia-usage/ (CLI, capability probe, quality system).
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ADAPTER_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ADAPTER_DIR.parent))
from contracts import (Authority, Capability, ComputeSource, Execution,
                       Provenance, SourceIdentity)
import registry as reg

SOURCE_ID = "nvidia-nim-hosted"
PROVIDER_ID = "nvidia"
CLI = "/home/hatch/workspace/skills/nvidia-nim/bin/nvidia-nim"
CAPABILITY_JSON = Path("/home/hatch/workspace/nvidia-usage/capability.json")


EVIDENCE_FILES = [
    Path("/home/hatch/workspace/nvidia-usage/probe-phase1.json"),
    Path("/home/hatch/workspace/nvidia-usage/probe-phase2.json"),
]


def _provenance_for(model_id: str, m: dict) -> Provenance:
    """RT-C3: honest provenance. Confidence derives from actual measurement
    metadata (successful probe count + sentinel verifications), never a
    hardcoded constant. evidence_ref must resolve to real files, or the
    claim is marked UNVERIFIED with confidence 0.0."""
    missing = [str(p) for p in EVIDENCE_FILES if not p.exists()]
    if missing:
        return Provenance(
            source="empirical_probe", confidence=0.0,
            evidence_ref="MISSING: " + ", ".join(missing))
    sizes = m.get("phase1_sizes") or {}
    n_ok = sum(1 for r in sizes.values() if r.get("http") == 200)
    n_sentinel = sum(1 for r in sizes.values()
                     if r.get("sentinel_hit_32tok"))
    confidence = round(min(0.95, 0.40 + 0.05 * n_ok + 0.05 * n_sentinel), 2)
    return Provenance(
        source="empirical_probe", confidence=confidence,
        evidence_ref="+".join(str(p) for p in EVIDENCE_FILES),
        verified_by="adapters.nvidia:_provenance_for",
        # Evidence age, not now: stamping now would re-date stale probes.
        verified_at=time.strftime(
            "%Y-%m-%dT%H:%M:%SZ",
            time.gmtime(min(p.stat().st_mtime for p in EVIDENCE_FILES))))


def _measured_caps() -> dict[str, Capability]:
    """Measured capabilities come from the empirical probe, never the brochure."""
    caps: dict[str, Capability] = {}
    if CAPABILITY_JSON.exists():
        try:
            data = json.loads(CAPABILITY_JSON.read_text())
        except Exception:
            return caps  # torn/corrupt capability file: fail closed
        for model_id, m in data.get("models", {}).items():
            obs = m.get("observed_hosted_max")
            if obs:
                prov = _provenance_for(model_id, m)
                caps[f"input_capacity_tokens:{model_id}"] = Capability(
                    name=f"input_capacity_tokens:{model_id}",
                    declared=m.get("model_max"),
                    measured=obs,
                    provenance=prov,
                    status="PROVEN" if prov.confidence > 0 else "UNVERIFIED")
    # Quality profile, when the pilot lands.
    qpath = Path("/home/hatch/workspace/nvidia-usage/quality")
    return caps


def describe() -> ComputeSource:
    return ComputeSource(
        identity=SourceIdentity(
            source_id=SOURCE_ID, provider_id=PROVIDER_ID,
            adapter_id="adapters.nvidia", version="hosted-2026-10-07",
            endpoint="integrate.api.nvidia.com",
            hardware="hosted (unknown)", runtime="hosted inference",
            availability_class="free-tier"),
        capabilities=_measured_caps(),
        cost_dims={"money": 0.0, "quota": "provider_budget_estimate=5000",
                   "rate_limit": "unverified", "unit": "frontier_call"},
        authority=Authority(can_compute=True),  # inference only; fail closed
        reliability={"successful_execution_rate": "unknown",
                     "notes": "no 429/402 observed 2026-10-07; one transient 503"})


def register_nvidia() -> str:
    return reg.register(describe())


def execute(model: str, prompt: str, max_tokens: int = 512,
            purpose: str = "", task_class: str = "",
            timeout: int = 300) -> Execution:
    """
    Normalized adapter execution. Runs the tracked CLI, records a universal
    Execution in the compute ledger (in addition to the legacy provider log).
    """
    from ledger import record as ledger_record, request_hash_for
    # IDENTITY (RT-2026-10-08-IDENT-1): every Execution chained here carries
    # the canonical hash of its request material. Never empty.
    # request_hash_for takes (source_id, prompt) — model is folded into the
    # prompt material so a different model is a different request.
    rh = request_hash_for(SOURCE_ID, f"{model}\x00{prompt}")
    # 39 RPM hard ceiling: the scheduler physically cannot issue call #40
    # in a rolling minute. This is execution gating, not a routing input.
    import nvidia_rpm as _rpm
    ok, bucket = _rpm.acquire()
    if not ok:
        ex = Execution(source_id=SOURCE_ID, status="rate_limited",
                       request_hash=rh,
                       configuration={"model": model},
                       latency_ms=0,
                       error={"message": "nvidia rpm bucket empty",
                              "retry_after_s": bucket["retry_after_s"]})
        ledger_record(ex)
        return ex
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write(prompt)
        pf = f.name
    t0 = time.time()
    try:
        p = subprocess.run(
            [CLI, "chat", "--model", model, "--prompt-file", pf,
             "--max-tokens", str(max_tokens),
             "--purpose", purpose or "adapter-call",
             "--task-class", task_class or "UNCLASSIFIED",
             "--timeout", str(timeout)],
            capture_output=True, text=True, timeout=timeout + 20)
    except subprocess.TimeoutExpired:
        ex = Execution(source_id=SOURCE_ID, status="timeout",
                       request_hash=rh,
                       configuration={"model": model},
                       latency_ms=int((time.time() - t0) * 1000),
                       error={"message": "adapter timeout"})
        ledger_record(ex)
        return ex
    finally:
        Path(pf).unlink(missing_ok=True)
    lat = int((time.time() - t0) * 1000)
    if p.returncode != 0:
        ex = Execution(source_id=SOURCE_ID, status="error",
                       request_hash=rh,
                       configuration={"model": model}, latency_ms=lat,
                       error={"message": p.stderr[-300:]})
        ledger_record(ex)
        return ex
    r = json.loads(p.stdout)
    usage = r.get("usage", {})
    # Extract response text. This CLI returns {"content": ...}; be liberal
    # in what we accept since the shape has varied. Reasoning models may
    # put output in reasoning_content with empty content.
    text = ""
    for key in ("content", "response", "text", "output"):
        if isinstance(r.get(key), str) and r[key].strip():
            text = r[key]
            break
    if not text:
        try:
            text = r["choices"][0]["message"]["content"] or ""
        except (KeyError, IndexError, TypeError):
            pass
    if not text:
        for key in ("reasoning_content", "reasoning"):
            if isinstance(r.get(key), str) and r[key].strip():
                text = r[key]
                break
    if not text:
        try:
            text = r["choices"][0]["message"].get("reasoning_content") or ""
        except (KeyError, IndexError, TypeError, AttributeError):
            pass
    ex = Execution(
        source_id=SOURCE_ID, status="success" if text else "invalid",
        request_hash=rh, input_ref=f"prompt-sha256:{rh}",
        configuration={"model": model, "max_tokens": max_tokens},
        output_tokens=usage.get("completion_tokens"),
        latency_ms=lat,
        cost={"prompt_tokens": usage.get("prompt_tokens"),
              "total_tokens": usage.get("total_tokens"),
              "purpose": purpose, "task_class": task_class})
    # WAR-001: raw output is immutable evidence. Persist it; the ledger
    # keeps metadata + pointer. A success with no recoverable output is
    # unverifiable work.
    raw_dir = Path(__file__).resolve().parent.parent / "raw"
    raw_dir.mkdir(exist_ok=True)
    raw_path = raw_dir / f"{ex.execution_id}.txt"
    raw_path.write_text(text)
    ex.raw_output_ref = str(raw_path)
    if not text:
        ex.error = {"message": "empty response text from model"}
    ledger_record(ex)
    return ex


if __name__ == "__main__":
    key = register_nvidia()
    print("registered:", key)
