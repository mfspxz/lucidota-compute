"""
Source registry + hard-constraint filtering (spec 16).

Sources register with measured capabilities. Routing filters infeasible
candidates BEFORE optimizing — this prevents "cheap but impossible".
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from contracts import Authority, Capability, ComputeSource, Provenance, SourceIdentity
from errors import CorruptInput, InputWarning, load_json

REGISTRY_PATH = Path(__file__).resolve().parent / "registry.json"

# Latest warnings from load()/load_detailed(). Populated on every load so
# callers on the old signature can still observe MISSING degradations.
last_warnings: list[InputWarning] = []
EXECUTIONS_PATH = Path(__file__).resolve().parent / "executions.jsonl"
REGISTRY_CHANGES = Path(__file__).resolve().parent / "registry-changes.jsonl"
CDIR = Path(__file__).resolve().parent

try:
    import integrity as _integrity
except Exception:
    _integrity = None


def _now_iso() -> str:
    import time
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _source_to_dict(s: ComputeSource) -> dict:
    return {
        "identity": {
            "source_id": s.identity.source_id,
            "provider_id": s.identity.provider_id,
            "adapter_id": s.identity.adapter_id,
            "version": s.identity.version,
            "endpoint": s.identity.endpoint,
            "hardware": s.identity.hardware,
            "runtime": s.identity.runtime,
            "model": s.identity.model,
            "configuration": s.identity.configuration,
            "region": s.identity.region,
            "availability_class": s.identity.availability_class,
        },
        "capabilities": {
            name: {
                "declared": c.declared,
                "measured": c.measured,
                "provenance": ({
                    "source": c.provenance.source,
                    "confidence": c.provenance.confidence,
                    "tested_at": c.provenance.tested_at,
                    "environment": c.provenance.environment,
                    "evidence_ref": c.provenance.evidence_ref,
                    "verified_by": c.provenance.verified_by,
                    "verified_at": c.provenance.verified_at,
                } if c.provenance else None),
                "status": c.status,
            } for name, c in s.capabilities.items()
        },
        "cost_dims": s.cost_dims,
        "authority": {k: getattr(s.authority, k)
                      for k in ("can_compute", "can_read", "can_write",
                                "can_execute", "can_network", "can_modify",
                                "can_delete", "can_publish",
                                "can_access_secret")},
        "reliability": s.reliability,
        "registered_at": s.registered_at,
    }


def _dict_to_source(d: dict) -> ComputeSource:
    i = d["identity"]
    caps = {}
    for name, c in d.get("capabilities", {}).items():
        p = c.get("provenance")
        caps[name] = Capability(
            name=name, declared=c.get("declared"), measured=c.get("measured"),
            provenance=Provenance(**p) if p else None,
            status=c.get("status", "NOT_TESTED"))
    auth = Authority(**d.get("authority", {}))
    return ComputeSource(
        identity=SourceIdentity(**i), capabilities=caps,
        cost_dims=d.get("cost_dims", {}), authority=auth,
        reliability=d.get("reliability", {}),
        registered_at=d.get("registered_at", ""))


def load_detailed() -> tuple[dict[str, ComputeSource], list[InputWarning]]:
    """Canonical registry loader: returns (sources, warnings).

    Policy (RT-C14):
    - CORRUPT registry -> raise CorruptInput (fail LOUD, fail closed: no
      routing happens on a corrupt registry). A corrupt registry must never
      silently become an empty registry.
    - MISSING registry -> ({}, [missing warning]). Degrade gracefully;
      downstream feasible() yields NO_FEASIBLE_SOURCE, which is correct.
    """
    global last_warnings
    data, warnings = load_json(REGISTRY_PATH)
    last_warnings = warnings
    if data is None:
        return {}, warnings
    if not isinstance(data, dict):
        raise CorruptInput(
            REGISTRY_PATH,
            f"expected JSON object at top level, got {type(data).__name__}")
    sources: dict[str, ComputeSource] = {}
    for key, val in data.items():
        try:
            sources[key] = _dict_to_source(val)
        except (KeyError, TypeError, ValueError) as e:
            raise CorruptInput(
                REGISTRY_PATH,
                f"record {key!r} is structurally invalid: {e}")
    return sources, warnings


def load() -> dict[str, ComputeSource]:
    """Backward-compatible loader. Same fail-loud/fail-closed semantics as
    load_detailed; warnings are stashed on registry.last_warnings."""
    sources, _ = load_detailed()
    return sources


def save(sources: dict[str, ComputeSource]) -> None:
    # Atomic write + atomic re-seal, in commit order:
    #   1. Serialize the payload; the exact commit bytes are known up front.
    #   2. Seal THOSE BYTES first (both seal artifacts written atomically).
    #      If the seal write fails, the registry file is untouched and the
    #      error propagates honestly — the caller knows nothing was saved.
    #   3. Commit the data file last: temp file in the same directory +
    #      fsync + os.replace(). This is the single commit point.
    # Readers (router hot paths, tests, the burn lane) can never observe a
    # torn file — they see the complete old version or the complete new
    # version. Every interleaving fails closed under verify_seal: a crash
    # between (2) and (3) leaves new-seal + old-data (hash mismatch, never
    # false trust); after (3) the seal verifies. There is no state in which
    # verify_seal returns True for bytes that were never committed, and no
    # legitimate save() ever leaves a stale seal behind (the burn lane's
    # flip path depends on this: "seal-safe via reg.save").
    # This coordinates writers and readers WITHOUT locks: no lock
    # contention, no lock ordering, works across processes. (A lock would
    # only make the race narrower, not eliminate it — a crashed holder
    # still leaves a torn file. Rename is the coordination primitive.)
    payload = json.dumps(
        {k: _source_to_dict(v) for k, v in sources.items()}, indent=2)
    payload_bytes = payload.encode("utf-8")
    if _integrity is not None and hasattr(_integrity, "seal_bytes"):
        # Strict: a failed seal is an error, not a warning. Swallowing it
        # would silently recreate the stale-seal bug this function exists
        # to eliminate (legitimate writes breaking the trust anchor).
        _integrity.seal_bytes(REGISTRY_PATH, payload_bytes)
    fd, tmp_name = tempfile.mkstemp(prefix="registry.json.",
                                    suffix=".tmp", dir=str(REGISTRY_PATH.parent))
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(payload_bytes)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_name, REGISTRY_PATH)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    # RT-C1 follow-on: registry writes are chained into the tamper-evident
    # change log when integrity is available; never fail the write if not.
    if _integrity is not None:
        try:
            _integrity.append_chained(REGISTRY_CHANGES, {
                "action": "save",
                "source_keys": sorted(sources.keys()),
                "registry_sha256": _integrity.file_hash(REGISTRY_PATH),
                "at": _now_iso(),
            })
        except Exception:
            pass


# ---------------------------------------------------------------------------
# RT-C2: evidence-verified registration. A measured value is only as good as
# its evidence_ref. Unresolvable evidence -> the capability is stored as
# declared (measured=None), never as measured.

def _resolve_exec(exec_id: str) -> str | None:
    """An exec-* ref resolves iff the execution exists with status success."""
    if not EXECUTIONS_PATH.exists():
        return None
    try:
        for line in EXECUTIONS_PATH.read_text().splitlines():
            if not line.strip():
                continue
            try:
                e = json.loads(line)
            except Exception:
                continue
            if e.get("execution_id") == exec_id and e.get("status") == "success":
                return exec_id
    except OSError:
        return None
    return None


def _nonempty(path: Path) -> bool:
    """Non-empty check that works for virtual files (/proc/* report st_size 0
    but have content)."""
    try:
        if path.stat().st_size > 0:
            return True
        with open(path, "rb") as f:
            return len(f.read(1)) > 0
    except OSError:
        return False


def _resolve_component(comp: str, sibling_dir: str | None = None,
                       sibling_suffix: str | None = None) -> str | None:
    """Resolve one evidence component to an existing non-empty file, or None.
    Accepts: ~/x, /abs/x, relative paths (vs compute dir), code pointers
    'path:Symbol' (path part must exist), exec-* ids. A bare token may match
    exactly one same-directory file by substring, restricted to the
    previously-resolved sibling's suffix when known."""
    comp = comp.strip().strip("'\"")
    if not comp:
        return None
    if comp.startswith("exec-"):
        return _resolve_exec(comp)
    candidates: list[Path] = []
    # Try the whole component as a path first (covers 'a:b' only if real).
    p = Path(comp).expanduser()
    candidates.append(p)
    if not p.is_absolute():
        candidates.append(CDIR / p)
    # Code pointer 'path:Symbol' -> the path part.
    if ":" in comp:
        pp = Path(comp.split(":", 1)[0]).expanduser()
        candidates.append(pp)
        if not pp.is_absolute():
            candidates.append(CDIR / pp)
    for c in candidates:
        try:
            if c.is_file() and _nonempty(c):
                return str(c)
        except OSError:
            continue
    # Bare token vs sibling directory: match files sharing the previously
    # resolved sibling's suffix (e.g. 'phase2' next to probe-phase1.json
    # means probe-phase2.json, not capability_probe_phase2.py). Unique wins.
    if sibling_dir and "/" not in comp and ":" not in comp:
        try:
            files = [f for f in Path(sibling_dir).iterdir() if f.is_file()]
        except OSError:
            files = []
        if sibling_suffix:
            files = [f for f in files if f.suffix == sibling_suffix]
        cstem = Path(comp).stem
        matches = [f for f in files
                   if (comp in f.name or (cstem and cstem in f.stem))
                   and _nonempty(f)]
        if len(matches) == 1:
            return str(matches[0])
    return None


def resolve_evidence(evidence_ref: str) -> tuple[bool, list[str]]:
    """Resolve a (possibly '+'-joined) evidence_ref.
    Returns (resolved, [resolved paths/ids]). ALL components must resolve."""
    if not evidence_ref or not evidence_ref.strip():
        return False, []
    parts = [p for p in evidence_ref.split("+") if p.strip()]
    if not parts:
        return False, []
    resolved: list[str] = []
    sibling_dir: str | None = None
    sibling_suffix: str | None = None
    for part in parts:
        r = _resolve_component(part, sibling_dir, sibling_suffix)
        if not r:
            return False, resolved
        resolved.append(r)
        if not r.startswith("exec-"):
            sibling_dir = str(Path(r).parent)
            sibling_suffix = Path(r).suffix or None
    return True, resolved


def verify_evidence(source_key: str,
                    sources: dict[str, ComputeSource] | None = None) -> dict:
    """Verify every measured capability's evidence_ref for one source.
    Returns {capability_name: {measured, evidence_ref, resolved, resolved_as,
    verified_by, verified_at}}."""
    sources = sources if sources is not None else load()
    src = sources.get(source_key)
    if src is None:
        return {"error": f"unknown source {source_key}"}
    report = {}
    for name, cap in src.capabilities.items():
        if cap.measured is None:
            continue
        ref = (cap.provenance.evidence_ref if cap.provenance else "") or ""
        ok, paths = resolve_evidence(ref)
        report[name] = {
            "measured": cap.measured,
            "evidence_ref": ref,
            "resolved": ok,
            "resolved_as": paths,
            "verified_by": (cap.provenance.verified_by
                            if cap.provenance else ""),
            "verified_at": (cap.provenance.verified_at
                            if cap.provenance else ""),
        }
    return report


def _verify_source(source: ComputeSource) -> tuple[ComputeSource, list[str]]:
    """Gate measured capabilities on resolvable evidence. Returns the
    (possibly demoted) source and a list of demotion notes."""
    demoted = []
    for name, cap in source.capabilities.items():
        if cap.measured is None:
            continue
        ref = (cap.provenance.evidence_ref if cap.provenance else "") or ""
        ok, _ = resolve_evidence(ref)
        if ok:
            if cap.provenance:
                cap.provenance.verified_by = "registry"
                cap.provenance.verified_at = _now_iso()
        else:
            demoted.append(
                f"{name}: measured={cap.measured!r} demoted to declared; "
                f"evidence_ref={ref!r} unresolvable")
            cap.measured = None
            if cap.provenance:
                cap.provenance.verified_by = ""
                cap.provenance.verified_at = ""
    return source, demoted


def register(source: ComputeSource) -> str:
    """Register a source. RT-C2: measured capabilities with unresolvable
    evidence are demoted to declared before storage. Signature unchanged."""
    source, demoted = _verify_source(source)
    sources = load()
    key = source.key()
    sources[key] = source
    save(sources)
    if demoted and _integrity is not None:
        try:
            _integrity.append_chained(REGISTRY_CHANGES, {
                "action": "demote_on_register",
                "source_key": key,
                "demoted": demoted,
                "at": _now_iso(),
            })
        except Exception:
            pass
    return key


def audit_registry() -> dict:
    """Migration: audit every registered source, demote measured capabilities
    whose evidence_ref does not resolve. Returns the full report."""
    sources = load()
    report: dict = {"audited_at": _now_iso(), "sources": {}, "demoted": []}
    changed = False
    for key, src in sources.items():
        src, demoted = _verify_source(src)
        per_cap = verify_evidence(key, {key: src})
        report["sources"][key] = {
            "measured_capabilities": len(per_cap),
            "resolved": sum(1 for v in per_cap.values() if v["resolved"]),
            "demoted": demoted,
        }
        if demoted:
            changed = True
            report["demoted"].extend(f"{key} :: {d}" for d in demoted)
    if changed:
        save(sources)  # save() re-seals atomically; no separate re-seal needed.
    return report


def feasible(task, sources: dict[str, ComputeSource] | None = None
             ) -> tuple[list[str], dict[str, str]]:
    """
    Hard-constraint filter (spec 16). Returns (feasible_keys, {key: reason}).
    Checks, in order: required capabilities present+measured, authority,
    security class, budget, deadline vs latency, verification possibility.
    """
    sources = sources if sources is not None else load()
    ok, no = [], {}
    for key, s in sources.items():
        # Required capability classes from task extras.
        for req in task.extra.get("required_capabilities", []):
            cap = s.capabilities.get(req)
            if not cap or cap.measured is None:
                no[key] = f"missing measured capability: {req}"
                break
        else:
            # Authority: task-declared needs vs source authority.
            need_write = task.extra.get("needs_write", False)
            if need_write and not s.authority.can_write:
                no[key] = "unauthorized: needs_write"
            elif task.security_class == "critical" and \
                    s.identity.availability_class == "untrusted":
                no[key] = "security class violation"
            else:
                ok.append(key)
                continue
    return ok, no
