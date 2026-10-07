"""
ai-router adapter — Zack's free failover router worker as a compute source.

Declared lanes come from the live /health endpoint. EVERYTHING here is
marked DECLARED, never measured: there is no probe data for this source,
and the protocol forbids promoting declarations to measurements.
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

SOURCE_ID = "ai-router-free"
PROVIDER_ID = "ai-router"
ROUTER_CALL = "/home/hatch/workspace/skills/ai-router/bin/router-call.py"
BASE_URL = "https://ai-router.cutecity.workers.dev"


def _health() -> dict:
    p = subprocess.run([ROUTER_CALL, "GET", "/health", "--full"],
                       capture_output=True, text=True, timeout=60)
    if p.returncode != 0:
        return {"error": p.stderr[-300:]}
    body = p.stdout.split("\n", 1)[1] if "\n" in p.stdout else p.stdout
    return json.loads(body)


def _declared_caps() -> dict[str, Capability]:
    """Declared only. No probe data exists for this source — honesty enforced."""
    caps: dict[str, Capability] = {}
    try:
        lanes = _health().get("lanes", {})
    except Exception as e:
        lanes = {}
        caps["health_endpoint"] = Capability(
            name="health_endpoint", declared="reachable", measured=None,
            status="UNKNOWN")
        return caps
    for name, l in lanes.items():
        caps[f"lane:{name}"] = Capability(
            name=f"lane:{name}",
            declared={"model": l.get("model"), "tier": l.get("tier"),
                      "configured": l.get("configured"),
                      "healthy": l.get("healthy"),
                      "rpmLimit": l.get("rpmLimit")},
            measured=None,  # NOT measured — no probe data. Protocol forbids promotion.
            provenance=Provenance(
                source="declared", confidence=0.5,
                evidence_ref=f"{BASE_URL}/health @ " + time.strftime(
                    "%Y-%m-%dT%H:%M:%SZ", time.gmtime())),
            status="NOT_TESTED")
    return caps


def describe() -> ComputeSource:
    return ComputeSource(
        identity=SourceIdentity(
            source_id=SOURCE_ID, provider_id=PROVIDER_ID,
            adapter_id="adapters.ai_router", version="worker-2026-10-07",
            endpoint=BASE_URL, hardware="hosted (cloudflare worker)",
            runtime="openai-compatible failover router",
            availability_class="free-tier"),
        capabilities=_declared_caps(),
        cost_dims={"money": 0.0, "unit": "router_call",
                   "quota": "per-lane rpm limits (declared)"},
        authority=Authority(can_compute=True),  # inference only; fail closed
        reliability={"successful_execution_rate": "unknown",
                     "notes": "4/13 lanes healthy (keyless) per /health 2026-10-07; "
                              "keyed lanes unconfigured"})


def register_ai_router() -> str:
    return reg.register(describe())


def execute(prompt: str, model: str = "openrouter/free",
            max_tokens: int = 512, timeout: int = 120) -> Execution:
    """
    One chat completion through the router. OpenAI-compatible request;
    the router fails over across its lanes. Records a universal Execution.
    """
    from ledger import record as ledger_record
    body = {"model": model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens, "stream": False}
    with tempfile.NamedTemporaryFile("w", suffix=".json",
                                     delete=False) as f:
        json.dump(body, f)
        df = f.name
    t0 = time.time()
    try:
        p = subprocess.run([ROUTER_CALL, "POST", "/v1/chat/completions",
                            "--data", "@" + df, "--full"],
                           capture_output=True, text=True,
                           timeout=timeout + 30)
    except subprocess.TimeoutExpired:
        ex = Execution(source_id=SOURCE_ID, status="timeout",
                       configuration={"model": model}, latency_ms=int(
                           (time.time() - t0) * 1000),
                       error={"message": "adapter timeout"})
        ledger_record(ex)
        return ex
    finally:
        Path(df).unlink(missing_ok=True)
    lat = int((time.time() - t0) * 1000)
    if p.returncode != 0 or not p.stdout.startswith("HTTP 200"):
        ex = Execution(source_id=SOURCE_ID, status="error",
                       configuration={"model": model}, latency_ms=lat,
                       error={"message": (p.stdout + p.stderr)[-300:]})
        ledger_record(ex)
        return ex
    raw = p.stdout.split("\n", 1)[1]
    try:
        r = json.loads(raw)
        usage = r.get("usage", {})
        text = r["choices"][0]["message"]["content"]
        served_by = r.get("model")
    except Exception as e:
        ex = Execution(source_id=SOURCE_ID, status="invalid",
                       configuration={"model": model}, latency_ms=lat,
                       error={"message": f"unparseable completion: {e}"})
        ledger_record(ex)
        return ex
    ex = Execution(source_id=SOURCE_ID, status="success",
                   configuration={"model": model, "max_tokens": max_tokens,
                                  "served_by": served_by},
                   output_tokens=usage.get("completion_tokens"),
                   latency_ms=lat,
                   cost={"prompt_tokens": usage.get("prompt_tokens"),
                         "total_tokens": usage.get("total_tokens"),
                         "upstream_cost": usage.get("cost", 0)})
    raw_dir = Path(__file__).resolve().parent.parent / "raw"
    raw_dir.mkdir(exist_ok=True)
    raw_path = raw_dir / f"{ex.execution_id}.txt"
    raw_path.write_text(text or "")
    ex.raw_output_ref = str(raw_path)
    ledger_record(ex)
    return ex


if __name__ == "__main__":
    key = register_ai_router()
    print("registered:", key)
