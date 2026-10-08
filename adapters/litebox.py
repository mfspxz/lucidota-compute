"""
LiteBox adapter — sandboxed organelle execution as a compute source.

LiteBox is the execution-isolation substrate UNDER the governor, never the
governor itself. Every capability below is MEASURED with wave-artifact
provenance; anything unmeasured is a declared gap, never a silent claim.
A bare number is not evidence.

Execution paths (recorded per execution, never silently substituted):
  1. liteboxd — HTTP API on 127.0.0.1, bearer-token gated (wave-6 lane-1).
  2. direct-backend — the litebox_run CLI driving the real LiteBoxBackend
     + enforcer in-process. Used when the daemon is unreachable.

Hard constraints are enforced at ADMISSION: tasks requiring fork/spawn or
network egress are rejected with the reason — never silently downgraded.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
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

SOURCE_ID = "litebox-linux-userland"
PROVIDER_ID = "local"
ADAPTER_ID = "adapters.litebox"

# Wave artifacts that ground every measured capability. The registry's
# RT-C2 gate demotes any measured claim whose evidence_ref does not
# resolve — these paths must stay valid.
GOAL = Path("/home/hatch/workspace/goals/litebox-library-os-organelle-execution-substrate")
E_ENFORCER = GOAL / "files/ENFORCER-2026-10-08.md"
E_WAVE3 = GOAL / "files/WAVE3-EXPERIMENT-2026-10-08.md"
E_WAVE3_RECEIPT = GOAL / "files/WAVE3-RECEIPT-2026-10-08.json"
E_ENFORCER_TESTS = (GOAL / "build/execution-backend/execution-backend"
                    / "tests/enforcer.rs")
E_LITEBOX_TESTS = (GOAL / "build/execution-backend/execution-backend"
                   / "tests/litebox_real.rs")
E_BOUNDARY = GOAL / "files/LITEBOX-BOUNDARY-EVIDENCE-2026-10-08.md"

LITEBOX_RUN = (GOAL / "build/execution-backend/target/debug/litebox_run")
# RT-C2 follow-up (2026-10-08): the direct-backend path used to rely on
# inherited LITEBOX_* env vars with no defaults — fresh-process execute()
# failed. Defaults below; explicit env still overrides.
RUNNER_BIN_DEFAULT = Path(
    "/home/hatch/workspace/litebox/litebox/target/debug/litebox_runner_linux_userland")
GUEST_STORE_DEFAULT = GOAL / "guest-store"   # durable (~/workspace persists)
SCRATCH_DEFAULT = Path("/tmp/litebox-scratch")  # ephemeral, recreated
ENFORCER_BIN_DEFAULT = (GOAL / "build/execution-backend/target/debug"
                        / "enforcer_shim")
RAW_DIR = ADAPTER_DIR.parent / "raw"

LITEBOXD_URL = os.environ.get("LITEBOXD_URL", "http://127.0.0.1:8471")
# Daemon (wave-6 lane-1) binds 127.0.0.1:8471 and mints its bearer token to
# this file (chmod 600). Explicit LITEBOXD_URL / LITEBOXD_TOKEN env wins.
LITEBOXD_TOKEN_FILE_DEFAULT = GOAL / "hidden_files/liteboxd-token"
LITEBOXD_HEALTH_TIMEOUT_S = 2.0


def _prov(evidence: str, confidence: float = 0.95) -> Provenance:
    return Provenance(
        source="empirical_probe",
        confidence=confidence,
        environment={"litebox_rev": "main@9e8155f",
                     "south": "linux_userland (no TUN)"},
        evidence_ref=evidence,
        verified_by="adapters.litebox:_measured_caps")


def _measured_caps() -> dict[str, Capability]:
    caps: dict[str, Capability] = {}

    caps["sandboxed_execution"] = Capability(
        name="sandboxed_execution",
        declared=True,
        measured={"backend": "litebox-linux-userland",
                  "wave3_guests_run": 28,
                  "wave3_established": 18},
        provenance=_prov(f"{E_WAVE3}+{E_WAVE3_RECEIPT}"),
        status="PROVEN")

    caps["fd_budget_enforced"] = Capability(
        name="fd_budget_enforced",
        declared={"budget": 64},
        measured={"budget": 64, "observed_emfile_at": 61,
                  "mechanism": "RLIMIT_NOFILE soft=hard (enforcer shim)"},
        provenance=_prov(f"{E_ENFORCER}+{E_ENFORCER_TESTS}"),
        status="PROVEN")

    caps["memory_budget_enforced"] = Capability(
        name="memory_budget_enforced",
        declared={"budget_bytes": 536870912},
        measured={"mapped_gib": 0, "signal": "ENOMEM",
                  "mechanism": "RLIMIT_AS soft=hard (enforcer shim; "
                               "cgroup v2 unavailable)"},
        provenance=_prov(f"{E_ENFORCER}+{E_ENFORCER_TESTS}"),
        status="PROVEN")

    caps["network_deny_syscall_layer"] = Capability(
        name="network_deny_syscall_layer",
        declared="deny",
        measured={"mode": "seccomp-BPF denylist on runner",
                  "socket_family": "EPERM at syscall layer",
                  "guest_observed": "emulation: socket() succeeds in-guest, "
                                    "silently blackholed (NOT observable deny)"},
        provenance=_prov(f"{E_ENFORCER}+{E_ENFORCER_TESTS}"),
        status="PROVEN")

    caps["cpu_budget_enforced"] = Capability(
        name="cpu_budget_enforced",
        declared={"budget": "wall_time_secs"},
        measured={"mechanism": "RLIMIT_CPU soft=hard",
                  "observed": "infinite burner SIGKILLed at budget "
                              "(signal 9, no SIGXCPU stage)"},
        provenance=_prov(f"{E_ENFORCER}+{E_ENFORCER_TESTS}"),
        status="PROVEN")

    caps["wall_clock_kill"] = Capability(
        name="wall_clock_kill",
        declared=True,
        measured={"budget_ms": 5000, "observed_kill_ms": 5008,
                  "case": "TCP connect hang killed at wall clock"},
        provenance=_prov(f"{E_WAVE3}+{E_LITEBOX_TESTS}"),
        status="PROVEN")

    caps["receipt_emission"] = Capability(
        name="receipt_emission",
        declared="lucidota-receipt/1",
        measured={"envelope": "lucidota-receipt/1",
                  "chain_links_verified": 29,
                  "chain": "GENESIS->scenario intact"},
        provenance=_prov(str(E_WAVE3_RECEIPT)),
        status="PROVEN")

    # Honest limitations: measured ABSENCES, not silent gaps.
    caps["process_spawn"] = Capability(
        name="process_spawn",
        declared=None,
        measured=False,
        provenance=_prov(f"{E_WAVE3}+{E_BOUNDARY}"),
        status="DISPROVEN")  # clone -> EINVAL on linux_userland

    caps["network_egress"] = Capability(
        name="network_egress",
        declared=None,
        measured=False,
        provenance=_prov(f"{E_WAVE3}+{E_ENFORCER}"),
        status="DISPROVEN")  # Deny is the only personality mode

    caps["guest_virtual_fd_table"] = Capability(
        name="guest_virtual_fd_table",
        declared=None,
        measured={"host_rlimit_nofile": 64, "guest_observed_fds": 8192},
        provenance=_prov(f"{E_WAVE3}+{E_ENFORCER}"),
        status="DISPROVEN")  # host RLIMIT does not reach the guest's
        # virtual fd table on this south — upstream issue material

    return caps


def describe() -> ComputeSource:
    return ComputeSource(
        identity=SourceIdentity(
            source_id=SOURCE_ID, provider_id=PROVIDER_ID,
            adapter_id=ADAPTER_ID, version="litebox main@9e8155f",
            endpoint="127.0.0.1 (liteboxd) or direct-backend",
            hardware="local x86-64",
            runtime="LiteBox linux_userland + governor enforcer shim",
            availability_class="local"),
        capabilities=_measured_caps(),
        cost_dims={"money": 0.0, "unit": "sandboxed_execution",
                   "quota": "unlimited-local"},
        # Fail closed: compute+execute only. The sandbox grants nothing else.
        authority=Authority(can_compute=True, can_execute=True,
                            can_write=False, can_network=False,
                            can_read=False),
        reliability={"successful_execution_rate": "unknown",
                     "notes": "wave-3: 18/28 hostile cases established; "
                              "10 fail open (documented, not hidden)"})


def register_litebox() -> str:
    return reg.register(describe())


# ---------------------------------------------------------------------------
# Admission: hard constraints, evaluated BEFORE any execution is attempted.

# INT-10 (2026-10-08): the adapter's measured evidence covers code
# execution only. Anything else is rejected at admission — flag-only
# admission of e.g. task_class="shell-exec" must not slip through.
_ADMITTED_TASK_CLASSES = {"code_execution"}


def admissible(task) -> tuple[bool, str]:
    """Returns (ok, reason). Fork and network-egress are rejected here —
    never silently downgraded to a weaker personality."""
    tc = task.task_class or ""
    if tc not in _ADMITTED_TASK_CLASSES:
        return (False, f"rejected at admission: task_class {tc!r} outside "
                f"the adapter's measured scope {sorted(_ADMITTED_TASK_CLASSES)}")
    extra = task.extra or {}
    if extra.get("needs_fork") or extra.get("needs_spawn"):
        return (False, "rejected at admission: process_spawn is DISPROVEN "
                "on litebox-linux-userland (clone -> EINVAL)")
    if extra.get("needs_network_egress"):
        return (False, "rejected at admission: network_egress is DISPROVEN "
                "on litebox-linux-userland (Deny is the only mode)")
    return (True, "admitted")


# ---------------------------------------------------------------------------
# Manifest construction: task -> ExecutionManifest (schema
# lucidota-execution-manifest/1, same field names as the Rust core).

def _code_hash_for(organelle_id: str, extra: dict) -> str:
    """Pin the manifest's code_hash honestly: caller-supplied, else the
    sha256 of the staged guest binary. Never the empty-string hash."""
    if extra.get("code_hash"):
        return extra["code_hash"]
    guest_dir = Path(os.environ.get("LITEBOX_GUEST_DIR",
                                    str(GUEST_STORE_DEFAULT)))
    guest = guest_dir / organelle_id
    if guest.is_file():
        import hashlib
        return hashlib.sha256(guest.read_bytes()).hexdigest()
    raise RuntimeError(
        f"no code_hash in task and no guest binary for {organelle_id!r} "
        f"in {guest_dir}")


def _manifest_for(task, organelle_id: str = "noop") -> dict:
    extra = task.extra or {}
    res = extra.get("resources", {})
    code_hash = _code_hash_for(organelle_id, extra)
    return {
        "schema": "lucidota-execution-manifest/1",
        "organelle": {"id": organelle_id, "version": "0.1.0",
                      "code_hash": code_hash},
        "authority": {"issuer": "governor",
                      "issued_at": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                                 time.gmtime()),
                      "expires_at": None, "capabilities": []},
        "inputs": [], "outputs": [],
        "resources": {
            "cpu_millicores": res.get("cpu_millicores", 2000),
            "memory_bytes": res.get("memory_bytes", 512 * 1024 * 1024),
            "max_fds": res.get("max_fds", 64),
            "max_pids": res.get("max_pids", 8),
            "wall_time_secs": res.get("wall_time_secs", 30),
            "max_output_bytes": res.get("max_output_bytes", 4096),
        },
        "personality": {
            "filesystem": "EmptyRoot",
            "process": "NoSpawn",
            "network": "Deny",
            "memory": "WritableData",
            "platform": "LinuxUserland",
            "isolation": "Process",
        },
        "evidence": {"level": "Basic", "retain_trace_digest": True,
                     "receipt_recipient": "governor"},
    }


# ---------------------------------------------------------------------------
# liteboxd path (preferred when reachable).

def _liteboxd_token() -> str | None:
    raw = os.environ.get("LITEBOXD_TOKEN", "")
    if not raw and LITEBOXD_TOKEN_FILE_DEFAULT.is_file():
        raw = str(LITEBOXD_TOKEN_FILE_DEFAULT)
    if not raw:
        return None
    p = Path(raw).expanduser()
    if p.is_file():
        return p.read_text().strip()
    return raw.strip() or None


def _liteboxd_health() -> bool:
    try:
        req = urllib.request.Request(f"{LITEBOXD_URL}/v1/health")
        tok = _liteboxd_token()
        if tok:
            req.add_header("Authorization", f"Bearer {tok}")
        with urllib.request.urlopen(req,
                                    timeout=LITEBOXD_HEALTH_TIMEOUT_S) as r:
            return r.status == 200
    except Exception:
        return False


def _execute_via_liteboxd(manifest: dict, timeout_s: int) -> dict:
    """Full lifecycle through the daemon. Returns the inspect payload."""
    tok = _liteboxd_token()
    if not tok:
        raise RuntimeError("liteboxd reachable but no LITEBOXD_TOKEN")

    def call(method: str, path: str, body: dict | None = None) -> dict:
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(f"{LITEBOXD_URL}{path}", data=data,
                                     method=method)
        req.add_header("Authorization", f"Bearer {tok}")
        req.add_header("Content-Type", "application/json")
        with urllib.request.urlopen(req, timeout=timeout_s + 10) as r:
            return json.loads(r.read().decode())

    prep = call("POST", "/v1/prepare", manifest)
    # Daemon returns handle as an object; the id string is the key.
    handle = prep["handle"]
    if isinstance(handle, dict):
        handle = handle["id"]
    try:
        start = call("POST", "/v1/start", {"handle": handle})
        # start is async (202 Accepted); poll inspect until the daemon
        # finalizes the receipt chain.
        insp = {"state": "unknown"}
        deadline = time.time() + timeout_s + 30
        while time.time() < deadline:
            insp = call("GET", f"/v1/inspect?handle={handle}")
            if insp.get("state") in ("finished", "unknown"):
                break
            time.sleep(2)
    finally:
        try:
            kill = call("POST", "/v1/kill", {"handle": handle})
        except Exception:
            kill = {"status": "kill-unknown"}
    return {"path": "liteboxd", "prepare": prep, "start": start,
            "inspect": insp, "kill": kill}


# ---------------------------------------------------------------------------
# direct-backend path (litebox_run CLI).

def _execute_via_direct(manifest: dict, timeout_s: int) -> dict:
    if not LITEBOX_RUN.is_file():
        raise RuntimeError(f"litebox_run not built at {LITEBOX_RUN}")
    env = dict(os.environ)
    env.setdefault("LITEBOX_RUNNER_BIN", str(RUNNER_BIN_DEFAULT))
    env.setdefault("LITEBOX_GUEST_DIR", str(GUEST_STORE_DEFAULT))
    env.setdefault("LITEBOX_SCRATCH_DIR", str(SCRATCH_DEFAULT))
    env.setdefault("LUCIDOTA_ENFORCER_BIN", str(ENFORCER_BIN_DEFAULT))
    # Fail closed with a clear message, not a cryptic launcher error.
    for k in ("LITEBOX_RUNNER_BIN", "LITEBOX_GUEST_DIR", "LUCIDOTA_ENFORCER_BIN"):
        if not Path(env[k]).exists():
            raise RuntimeError(
                f"direct-backend misconfigured: {k}={env[k]} does not exist")
    Path(env["LITEBOX_SCRATCH_DIR"]).mkdir(parents=True, exist_ok=True)
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".json",
                                     delete=False) as f:
        json.dump(manifest, f)
        mf = f.name
    try:
        p = subprocess.run([str(LITEBOX_RUN), mf], capture_output=True,
                           text=True, timeout=timeout_s + 30, env=env)
    finally:
        Path(mf).unlink(missing_ok=True)
    if p.returncode != 0 or not p.stdout.strip():
        raise RuntimeError(f"litebox_run failed rc={p.returncode} "
                           f"stderr={p.stderr[-300:]}")
    out = json.loads(p.stdout)
    out["path"] = "direct-backend"
    return out


# ---------------------------------------------------------------------------
# INT-03 (2026-10-08): receipt-chain re-verification.
#
# The adapter must not trust the daemon's claimed seal. Recompute every
# payload hash (sha256 of compact insertion-order JSON — the daemon's
# serde_json::to_string) and check prev_hash linkage from the GENESIS
# anchor. A forged or tampered chain is recorded as an error, never as
# a success.

def _verify_daemon_chain(receipt) -> tuple:
    import hashlib
    if not isinstance(receipt, list) or not receipt:
        return (False, None, "empty or missing receipt chain")
    prev = "GENESIS"
    tip = None
    for i, link in enumerate(receipt):
        if not isinstance(link, dict):
            return (False, None, f"link {i} not an object")
        if link.get("prev_hash") != prev:
            return (False, None, f"link {i} prev_hash break")
        payload = link.get("payload")
        if not isinstance(payload, dict):
            return (False, None, f"link {i} payload not an object")
        canon = json.dumps(payload, separators=(",", ":"),
                           ensure_ascii=False).encode("utf-8")
        if hashlib.sha256(canon).hexdigest() != link.get("payload_hash"):
            return (False, None, f"link {i} payload_hash mismatch")
        prev = link["payload_hash"]
        tip = prev
    return (True, tip, "chain verified")


# ---------------------------------------------------------------------------
# Normalized execution entry point.

def execute(task, organelle_id: str = "noop",
            timeout: int = 60) -> Execution:
    """
    Run a task in the LiteBox sandbox. Admission first (fork/egress
    rejected, never downgraded), then liteboxd if reachable, else the
    direct backend. Records a universal Execution in the compute ledger.
    """
    from ledger import record as ledger_record, request_hash_for

    rh = request_hash_for(SOURCE_ID, json.dumps(
        {"task_class": task.task_class, "organelle": organelle_id,
         "extra": task.extra}, sort_keys=True))
    input_ref = f"manifest-sha256:{rh}"

    ok, reason = admissible(task)
    if not ok:
        ex = Execution(source_id=SOURCE_ID, status="invalid",
                       request_hash=rh, input_ref=input_ref,
                       configuration={"organelle_id": organelle_id,
                                      "admission": reason},
                       error={"message": reason})
        ledger_record(ex)
        return ex

    manifest = _manifest_for(task, organelle_id)
    wall = manifest["resources"]["wall_time_secs"]
    t0 = time.time()
    path_used = None
    try:
        if _liteboxd_health():
            path_used = "liteboxd"
            res = _execute_via_liteboxd(manifest, wall)
            detail = res.get("inspect", {})
        else:
            path_used = "direct-backend"
            res = _execute_via_direct(manifest, wall)
            detail = res
    except Exception as e:
        ex = Execution(source_id=SOURCE_ID, status="error",
                       request_hash=rh, input_ref=input_ref,
                       configuration={"organelle_id": organelle_id,
                                      "path": path_used or "unknown"},
                       latency_ms=int((time.time() - t0) * 1000),
                       error={"message": str(e)[:500]})
        ledger_record(ex)
        return ex

    lat = int((time.time() - t0) * 1000)
    # INT-03: re-verify the daemon's receipt chain before trusting anything
    # it claims. A broken chain is an error Execution, never a success.
    if path_used == "liteboxd":
        chain_ok, _tip, chain_reason = _verify_daemon_chain(
            (res.get("inspect") or {}).get("receipt"))
        if not chain_ok:
            ex = Execution(
                source_id=SOURCE_ID, status="error",
                request_hash=rh, input_ref=input_ref,
                configuration={"organelle_id": organelle_id,
                               "execution_path": path_used,
                               "chain_verification": chain_reason},
                latency_ms=lat,
                error={"message": "receipt chain failed verification: "
                                  + chain_reason})
            ledger_record(ex)
            return ex
    # Normalize across both paths.
    if path_used == "liteboxd":
        # The daemon returns the receipt FRAGMENT CHAIN (a list); the chain
        # tip (last fragment's payload_hash) seals the execution, and the
        # exit code lives in the chain's execution-final event payload.
        _rcpt = detail.get("receipt")
        exit_code = None
        receipt_seal = None
        if isinstance(_rcpt, list):
            for link in _rcpt:
                if not isinstance(link, dict):
                    continue
                receipt_seal = link.get("payload_hash") or receipt_seal
                _pl = link.get("payload") or {}
                if isinstance(_pl, dict) and _pl.get("kind") == "execution-final":
                    _det = _pl.get("detail")
                    _det = _det if isinstance(_det, dict) else {}
                    exit_code = _pl.get("exit_code", _det.get("exit_code"))
        elif isinstance(_rcpt, dict):
            receipt_seal = _rcpt.get("final_seal")
        if exit_code is None:
            exit_code = ((res.get("start") or {}).get("exit_code")
                         if isinstance(res.get("start"), dict) else None)
        receipt_seal = receipt_seal or res.get("receipt_final_seal")
        # _execute_via_liteboxd returns no "status" key; derive from inspect.
        status = "success" if detail.get("state") == "finished" else "error"
    else:
        exit_code = res.get("exit_code")
        receipt_seal = res.get("receipt_final_seal")
        status = "success" if res.get("status") == "success" else "error"

    ex = Execution(
        source_id=SOURCE_ID, status=status,
        request_hash=rh, input_ref=input_ref,
        configuration={"organelle_id": organelle_id,
                       "manifest_hash": res.get("manifest_hash") or (
                           (res.get("prepare") or {}).get("handle") or {}
                       ).get("manifest_hash"),
                       "execution_path": path_used,
                       "exit_code": exit_code,
                       "receipt_final_seal": receipt_seal},
        latency_ms=lat,
        cost={"unit": "sandboxed_execution", "money": 0.0})
    # Raw output sacred: persist the backend's JSON result + guest stdout.
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    raw_path = RAW_DIR / f"{ex.execution_id}.txt"
    raw_path.write_text(json.dumps(res, indent=2)[:200000])
    ex.raw_output_ref = str(raw_path)
    ledger_record(ex)
    return ex


if __name__ == "__main__":
    key = register_litebox()
    print("registered:", key)
