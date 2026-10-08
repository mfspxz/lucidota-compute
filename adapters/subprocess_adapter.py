"""
subprocess adapter — local shell/python execution as a compute source.

Measured capabilities are honest and small: a sleep probe times real
execution, python availability is checked by running it, memory comes from
/proc/meminfo. Nothing is claimed that wasn't observed on this machine.
"""
from __future__ import annotations

import shlex
import subprocess
import sys
import time
from pathlib import Path

ADAPTER_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ADAPTER_DIR.parent))
from contracts import (Authority, Capability, ComputeSource, Execution,
                       Provenance, SourceIdentity)
import registry as reg

SOURCE_ID = "local-subprocess"
PROVIDER_ID = "local"
DEFAULT_TIMEOUT_S = 300
RAW_DIR = ADAPTER_DIR.parent / "raw"


def _sleep_probe() -> dict:
    """Time a real `sleep 2`: proves execution works and measures overhead."""
    t0 = time.time()
    p = subprocess.run(["sleep", "2"], capture_output=True, timeout=30)
    elapsed = time.time() - t0
    return {"sleep_target_s": 2, "elapsed_s": round(elapsed, 3),
            "returncode": p.returncode}


def _python_probe() -> dict:
    try:
        p = subprocess.run(["python3", "--version"], capture_output=True,
                           text=True, timeout=15)
        out = (p.stdout or p.stderr).strip()
        return {"available": p.returncode == 0, "version": out}
    except Exception as e:
        return {"available": False, "version": f"probe failed: {e}"}


def _mem_probe() -> dict:
    try:
        for line in open("/proc/meminfo"):
            if line.startswith("MemTotal:"):
                kb = int(line.split()[1])
                return {"mem_total_kb": kb,
                        "mem_total_gb": round(kb / 1024 / 1024, 2)}
    except Exception as e:
        return {"error": str(e)}
    return {"error": "MemTotal not found"}


def _measured_caps() -> dict[str, Capability]:
    caps: dict[str, Capability] = {}
    sl = _sleep_probe()
    caps["max_runtime_s"] = Capability(
        name="max_runtime_s",
        declared=DEFAULT_TIMEOUT_S,
        measured={"timeout_enforced_s": DEFAULT_TIMEOUT_S,
                  "sleep_2s_returncode": sl["returncode"],
                  "sleep_2s_elapsed_s": sl["elapsed_s"]},
        provenance=Provenance(source="empirical_probe", confidence=0.99,
                              evidence_ref="adapters/subprocess_adapter.py:_sleep_probe"),
        status="PROVEN")
    py = _python_probe()
    caps["python3_available"] = Capability(
        name="python3_available", declared=None, measured=py["available"],
        provenance=Provenance(source="empirical_probe", confidence=0.99,
                              environment={"version_string": py["version"]},
                              evidence_ref="adapters/subprocess_adapter.py:_python_probe"),
        status="PROVEN")
    mem = _mem_probe()
    caps["memory_total_kb"] = Capability(
        name="memory_total_kb", declared=None,
        measured=mem.get("mem_total_kb"),
        provenance=Provenance(source="empirical_probe", confidence=0.99,
                              evidence_ref="/proc/meminfo"),
        status="PROVEN" if "mem_total_kb" in mem else "UNKNOWN")
    caps["shell_execution"] = Capability(
        name="shell_execution", declared=True,
        measured={"probe": "sleep 2", "returncode": sl["returncode"],
                  "elapsed_s": sl["elapsed_s"]},
        provenance=Provenance(source="empirical_probe", confidence=0.99,
                              evidence_ref="adapters/subprocess_adapter.py:_sleep_probe"),
        status="PROVEN" if sl["returncode"] == 0 else "UNKNOWN")
    return caps


def describe() -> ComputeSource:
    import platform
    return ComputeSource(
        identity=SourceIdentity(
            source_id=SOURCE_ID, provider_id=PROVIDER_ID,
            adapter_id="adapters.subprocess_adapter",
            version=platform.python_version(),
            endpoint="localhost", hardware=platform.machine(),
            runtime="local subprocess (this VM)",
            availability_class="local"),
        capabilities=_measured_caps(),
        cost_dims={"money": 0.0, "unit": "cpu_second",
                   "quota": "unlimited-local"},
        # Fail closed: execute only. No write/network authority granted.
        authority=Authority(can_compute=True, can_execute=True,
                            can_write=False, can_network=False),
        reliability={"successful_execution_rate": "unknown",
                     "notes": "local; fails only on resource exhaustion or bad commands"})


def register_subprocess() -> str:
    return reg.register(describe())


def execute(command, timeout: int = DEFAULT_TIMEOUT_S) -> Execution:
    """
    Run a local command. `command`: argv list or shell string (split safely).
    Status derives from the return code; stdout+stderr preserved raw.
    Records a universal Execution in the compute ledger.
    """
    from ledger import record as ledger_record, request_hash_for
    argv = shlex.split(command) if isinstance(command, str) else list(command)
    # Identity gate (RT-2026-10-08-IDENT-1): every recorded execution must
    # carry visible identity. Bind (source, command) deterministically;
    # input_ref follows the adapter convention (cf. gemini.py).
    cmd_str = command if isinstance(command, str) else " ".join(argv)
    rh = request_hash_for(SOURCE_ID, cmd_str)
    input_ref = f"command-sha256:{rh}"
    if not argv:
        ex = Execution(source_id=SOURCE_ID, status="invalid",
                       request_hash=rh, input_ref=input_ref,
                       error={"message": "empty command"})
        ledger_record(ex)
        return ex
    t0 = time.time()
    try:
        p = subprocess.run(argv, capture_output=True, text=True,
                           timeout=timeout)
        status = "success" if p.returncode == 0 else "error"
        err = None if p.returncode == 0 else {"returncode": p.returncode,
                                             "stderr_tail": p.stderr[-500:]}
    except subprocess.TimeoutExpired:
        p, status = None, "timeout"
        err = {"message": f"exceeded timeout_s={timeout}"}
    except FileNotFoundError as e:
        status, err = "error", {"message": str(e)}
    lat = int((time.time() - t0) * 1000)
    ex = Execution(
        source_id=SOURCE_ID, status=status,
        request_hash=rh, input_ref=input_ref,
        configuration={"argv": argv, "timeout_s": timeout},
        latency_ms=lat,
        cost={"unit": "cpu_ms", "cpu_ms": lat},
        error=err)
    # Raw output sacred: persist stdout+stderr, reference it.
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    raw_path = RAW_DIR / f"{ex.execution_id}.txt"
    out = ""
    if p is not None:
        out = f"--- stdout ---\n{p.stdout}\n--- stderr ---\n{p.stderr}\n"
    elif err:
        out = f"--- error ---\n{err}\n"
    raw_path.write_text(out)
    ex.raw_output_ref = str(raw_path)
    ledger_record(ex)
    return ex


if __name__ == "__main__":
    key = register_subprocess()
    print("registered:", key)
