"""
Gemini adapter — Google hosted inference as a compute source.

Direct REST against generativelanguage.googleapis.com (v1beta).
The API key lives in ~/workspace/keys/GEMINI_KEY (mode 600) and is read
at call time; it is never logged, never echoed, never embedded in errors.

Measured 2026-10-08 (evidence: ~/workspace/gemini-usage/):
- 50 models listed; gemini-2.5-flash 404s for this key (new-user cutoff,
  API directs to gemini-3.8-flash) -> default model gemini-3.8-flash.
- gemini-3.8-flash completion: HTTP 200, text extracted, ~2-7s typical.
- 7020-token input processed at HTTP 200 (context handling proven).
- 5 rapid calls (2s spacing): 4x200 then 503 overloaded -> 10 RPM ceiling.
- gemini-3.1-pro-preview: 429 quota-exceeded -> pro models effectively
  unavailable on this free key (recorded as DISPROVEN, not UNKNOWN).
"""
from __future__ import annotations

import json
import sys
import time
import urllib.request
import urllib.error
from pathlib import Path

ADAPTER_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ADAPTER_DIR.parent))
from contracts import (Authority, Capability, ComputeSource, Execution,
                       Provenance, SourceIdentity)
import registry as reg

SOURCE_ID = "gemini-direct"
PROVIDER_ID = "gemini"
BASE = "https://generativelanguage.googleapis.com/v1beta"
KEY_PATH = Path("/home/hatch/workspace/keys/GEMINI_KEY")
DEFAULT_MODEL = "gemini-3.8-flash"

EVIDENCE_FILES = [
    Path("/home/hatch/workspace/gemini-usage/probe-2026-10-08.json"),
    Path("/home/hatch/workspace/gemini-usage/models-list.json"),
]


def _read_key() -> str:
    # Key is read transiently and never logged. A missing/unreadable key
    # is a hard failure, not a silent fallback.
    return KEY_PATH.read_text().strip()


def _scrubbed_url(url: str) -> str:
    return url.split("?key=")[0] + "?key=<redacted>"


def _provenance_for() -> Provenance:
    """Honest provenance: confidence from actual probe outcomes."""
    try:
        probe = json.loads(EVIDENCE_FILES[0].read_text())
    except Exception:
        return Provenance(source="empirical_probe", confidence=0.0,
                          evidence_ref="MISSING: " + str(EVIDENCE_FILES[0]))
    ok = 0
    checks = [
        probe.get("basic_flash_v2", {}).get("http") == 200,
        probe.get("context_10k", {}).get("http") == 200,
        sum(1 for c in probe.get("rpm_5rapid_flash", {}).get("calls", [])
            if c.get("http") == 200) >= 3,
        probe.get("basic_pro", {}).get("http") == 429,  # measured limit
    ]
    ok = sum(1 for c in checks if c)
    confidence = round(min(0.95, 0.35 + 0.15 * ok), 2)
    missing = [str(p) for p in EVIDENCE_FILES if not p.exists()]
    if missing:
        return Provenance(source="empirical_probe", confidence=0.0,
                          evidence_ref="MISSING: " + ", ".join(missing))
    return Provenance(
        source="empirical_probe", confidence=confidence,
        evidence_ref="+".join(str(p) for p in EVIDENCE_FILES),
        verified_by="adapters.gemini:_provenance_for",
        # Evidence age, not now: stamping now would re-date stale probes.
        verified_at=time.strftime(
            "%Y-%m-%dT%H:%M:%SZ",
            time.gmtime(min(p.stat().st_mtime for p in EVIDENCE_FILES))))


def _measured_caps() -> dict[str, Capability]:
    caps: dict[str, Capability] = {}
    prov = _provenance_for()
    ok = prov.confidence > 0
    status = "PROVEN" if ok else "UNVERIFIED"
    try:
        models = json.loads(EVIDENCE_FILES[1].read_text())["models"]
        flash = next(m for m in models if m[0] == "models/gemini-3.8-flash")
    except Exception:
        flash = None
    caps["input_capacity_tokens:gemini-3.8-flash"] = Capability(
        name="input_capacity_tokens:gemini-3.8-flash",
        declared=flash[1] if flash else None,   # 1048576 per models.list
        measured=7020,  # probe input processed at HTTP 200
        provenance=prov, status=status)
    caps["completion:gemini-3.8-flash"] = Capability(
        name="completion:gemini-3.8-flash",
        declared="generateContent v1beta",
        measured={"http_200": True, "text_extracted": True,
                  "typical_latency_ms": "2000-7000"},
        provenance=prov, status=status)
    caps["rpm_behavior"] = Capability(
        name="rpm_behavior",
        declared="free-tier 15 RPM (nominal)",
        measured={"rapid_5_at_2s_spacing": "4x200 then 503 overloaded",
                  "adapter_ceiling_rpm": 10,
                  "note": "wire demonstrated less than brochure; "
                          "ceiling set conservatively"},
        provenance=prov, status=status)
    caps["pro_models_available"] = Capability(
        name="pro_models_available",
        declared="gemini-3.1-pro-preview listed",
        measured=False,  # 429 quota-exceeded on this free key
        provenance=prov,
        status="DISPROVEN" if ok else "UNVERIFIED")
    caps["legacy_2.5-flash_available"] = Capability(
        name="legacy_2.5-flash_available",
        declared="gemini-2.5-flash",
        measured=False,  # 404: no longer available to new users
        provenance=prov,
        status="DISPROVEN" if ok else "UNVERIFIED")
    return caps


def describe() -> ComputeSource:
    return ComputeSource(
        identity=SourceIdentity(
            source_id=SOURCE_ID, provider_id=PROVIDER_ID,
            adapter_id="adapters.gemini", version="rest-2026-10-08",
            endpoint="generativelanguage.googleapis.com",
            hardware="hosted (unknown)", runtime="hosted inference",
            availability_class="free-tier"),
        capabilities=_measured_caps(),
        cost_dims={"money": 0.0, "quota": "free-tier",
                   "rate_limit": "10 RPM adapter ceiling (measured)",
                   "unit": "gemini_call"},
        authority=Authority(can_compute=True),  # inference only; fail closed
        reliability={"successful_execution_rate": "unknown",
                     "notes": "4/5 rapid calls 200 then 503 observed "
                              "2026-10-08; pro models 429 on free key"})


def register_gemini() -> str:
    return reg.register(describe())


def execute(model: str = DEFAULT_MODEL, prompt: str = "",
            max_tokens: int = 512, purpose: str = "",
            task_class: str = "", timeout: int = 120) -> Execution:
    """
    One generateContent call. Records a universal Execution in the
    compute ledger; raw output persisted immutably.
    """
    from ledger import record as ledger_record, request_hash_for
    import gemini_rpm as _rpm
    # IDENTITY (RT-2026-10-08-IDENT-1): every Execution chained here carries
    # the canonical hash of its request material. Never empty.
    # request_hash_for takes (source_id, prompt) — model is folded into the
    # prompt material so a different model is a different request.
    rh = request_hash_for(SOURCE_ID, f"{model}\x00{prompt}")
    ok, bucket = _rpm.acquire()
    if not ok:
        ex = Execution(source_id=SOURCE_ID, status="rate_limited",
                       request_hash=rh,
                       configuration={"model": model},
                       latency_ms=0,
                       error={"message": "gemini rpm bucket empty",
                              "retry_after_s": bucket["retry_after_s"]})
        ledger_record(ex)
        return ex
    body = json.dumps(
        {"contents": [{"parts": [{"text": prompt}]}],
         "generationConfig": {"maxOutputTokens": max_tokens,
                              "temperature": 0.7}}).encode()
    url = f"{BASE}/models/{model}:generateContent?key={_read_key()}"
    t0 = time.time()
    try:
        req = urllib.request.Request(
            url, data=body, headers={"Content-Type": "application/json"})
        r = urllib.request.urlopen(req, timeout=timeout)
        raw = r.read().decode("utf-8", errors="replace")
        http = r.status
    except urllib.error.HTTPError as e:
        lat = int((time.time() - t0) * 1000)
        ex = Execution(source_id=SOURCE_ID, status="rate_limited"
                       if e.code == 429 else "error",
                       request_hash=rh,
                       configuration={"model": model}, latency_ms=lat,
                       error={"message": f"HTTP {e.code} from "
                              f"{_scrubbed_url(url)}"})
        ledger_record(ex)
        return ex
    except Exception as e:
        lat = int((time.time() - t0) * 1000)
        ex = Execution(source_id=SOURCE_ID, status="timeout"
                       if "timed out" in str(e).lower() else "error",
                       request_hash=rh,
                       configuration={"model": model}, latency_ms=lat,
                       error={"message": f"{type(e).__name__}: {str(e)[:200]}"})
        ledger_record(ex)
        return ex
    lat = int((time.time() - t0) * 1000)
    try:
        d = json.loads(raw)
        text = "".join(p.get("text", "")
                       for c in d.get("candidates", [])
                       for p in c.get("content", {}).get("parts", []))
        usage = d.get("usageMetadata", {})
    except RecursionError:
        # Hostile deeply-nested provider body -- same treatment as C17-001:
        # a codec accident like any other unparseable response, named not
        # raw. Named explicitly rather than relying on the broad except
        # below, so a hostile body can never surface an unnamed failure.
        ex = Execution(source_id=SOURCE_ID, status="invalid",
                       request_hash=rh,
                       configuration={"model": model}, latency_ms=lat,
                       error={"message": "unparseable response: "
                              "RecursionError (hostile nesting depth)"})
        ledger_record(ex)
        return ex
    except Exception as e:
        ex = Execution(source_id=SOURCE_ID, status="invalid",
                       request_hash=rh,
                       configuration={"model": model}, latency_ms=lat,
                       error={"message": f"unparseable response: {e}"})
        ledger_record(ex)
        return ex
    ex = Execution(
        source_id=SOURCE_ID, status="success" if text else "invalid",
        request_hash=rh, input_ref=f"prompt-sha256:{rh}",
        configuration={"model": model, "max_tokens": max_tokens},
        output_tokens=usage.get("candidatesTokenCount"),
        latency_ms=lat,
        cost={"prompt_tokens": usage.get("promptTokenCount"),
              "total_tokens": usage.get("totalTokenCount"),
              "purpose": purpose, "task_class": task_class})
    raw_dir = ADAPTER_DIR.parent / "raw"
    raw_dir.mkdir(exist_ok=True)
    raw_path = raw_dir / f"{ex.execution_id}.txt"
    raw_path.write_text(text or "")
    ex.raw_output_ref = str(raw_path)
    if not text:
        ex.error = {"message": "empty response text from model"}
    ledger_record(ex)
    return ex


if __name__ == "__main__":
    key = register_gemini()
    print("registered:", key)
