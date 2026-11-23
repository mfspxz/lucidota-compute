#!/usr/bin/env python3
"""compute organelle surface adapter (Tier B).

Thin unix-socket JSON-lines adapter between the organelle-host and this repo's
real capability units. Computation stays in its language; authority, receipts,
kill, and resource envelope are enforced by the host.

Modes (per op — mechanical, no business logic):
  call    import <module> from the repo root and call <func>(**input).
          Dataclass params (Execution/ComputeSource/TaskFeatures/
          RoutingDecision) are built as <Class>(**dict) — top-level only;
          nested structures stay dicts (fail-closed TypeError on mismatch).
  pymod   run `python3 -m pipeline.driver` with the op's forced mode flags
          (cwd forced to the repo root for `from pipeline import ...`).
  subproc run `python3 merge.py <subcommand>` (merge.py's real CLI shape).

Default socket path: $XDG_RUNTIME_DIR/organelle-host.sock
(env ORGANELLE_SOCK or --sock overrides).

Single-owner discipline: serve() refuses to start when a live adapter
already owns the socket path (connect probe); only a stale socket file
(no listener) is unlinked. A second instance must use --sock /
ORGANELLE_SOCK. (Before 2026-11-20 the file was unlinked unconditionally,
so a second adapter silently stole the path and orphaned the first.)

Wire replies mirror surface-unix WireResponse:
  {"id":N,"ok":bool,"output":...|null,"error":null|{"verdict":..,"reason":..},
   "receipt":"adapter-interim:sha256:<hex>"}
The receipt is content-addressed over the response; the host replaces it
with a chain receipt at registration.

Special ops (handled internally, never dispatched):
  suspend -> ok with checkpoint note (in-process calls are bounded; the
             pipeline driver checkpoints itself)
  kill    -> final receipt then the adapter exits

Usage:
  adapter.py [--sock PATH]            # serve forever on the socket
  echo '<json request>' | adapter.py --once [--sock PATH]
"""

import argparse
import dataclasses
import importlib
import json
import os
import re
import signal
import socket
import subprocess
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO_ROOT)
SOCK_DEFAULT = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "organelle-host.sock")
TIMEOUT_SECS = 900  # matches execution.json resource_envelope.wall_time_secs

# (codon, op) -> (mode, module_or_script, func_or_subcommand, {param: dataclass})
DISPATCH = {
    ('cp', 'dry_run'): ('pymod', 'pipeline.driver', None, None),
    ('cp', 'shadow_run'): ('pymod', 'pipeline.driver', None, None),
    ('cp', 'live_run'): ('pymod', 'pipeline.driver', None, None),
    ('cd', 'create_dispatch'): ('call', 'dispatch', 'create_dispatch', {'decision': 'contracts.RoutingDecision'}),
    ('cd', 'complete_dispatch'): ('call', 'dispatch', 'complete_dispatch', None),
    ('cd', 'reconcile'): ('call', 'dispatch', 'reconcile', None),
    ('cr', 'register'): ('call', 'registry', 'register', {'source': 'contracts.ComputeSource'}),
    ('cr', 'list'): ('call', 'registry', 'load', None),
    ('cr', 'feasible'): ('call', 'registry', 'feasible', {'task': 'contracts.TaskFeatures'}),
    ('cb', 'cycle'): ('call', 'burn', 'run_pipeline_cycle', None),
    ('cb', 'status'): ('statusfile', 'burn.STATUS.json', None, None),
    ('cl', 'record'): ('call', 'ledger', 'record', {'execution': 'contracts.Execution'}),
    ('cl', 'verify_envelopes'): ('call', 'ledger', 'verify_envelopes', None),
    ('ev', 'wrap'): ('call', 'envelope', 'wrap', None),
    ('ev', 'verify'): ('call', 'envelope', 'verify', None),
    ('ev', 'verify_chain'): ('call', 'envelope', 'verify_chain', None),
    ('cc', 'derive_status'): ('call', 'court', 'derive_status', None),
    ('cc', 'request_completion_review'): ('call', 'court', 'request_completion_review', None),
    ('co', 'decide'): ('call', 'router', 'decide', {'task': 'contracts.TaskFeatures'}),
    ('gv', 'govern'): ('call', 'governor', 'govern', {'task': 'contracts.TaskFeatures'}),
    ('gv', 'audit'): ('call', 'governor', 'audit', None),
    ('ci', 'seal'): ('call', 'integrity', 'seal', None),
    ('ci', 'verify_seal'): ('call', 'integrity', 'verify_seal', None),
    ('cy', 'recover_chained_log'): ('call', 'recovery', 'recover_chained_log', None),
    ('cy', 'recover_dispatches'): ('call', 'recovery', 'recover_dispatches', None),
    ('me', 'check'): ('subproc', 'merge.py', 'check', None),
    ('me', 'merge'): ('subproc', 'merge.py', 'merge', None),
    ('me', 'owners'): ('subproc', 'merge.py', 'owners', None),
    ('cf', 'verify_claim'): ('call', 'independent_verifier', 'run', None),
    ('cx', 'execute'): ('call', 'adapters.{adapter}', 'execute', None),
}

# op -> forced leading args for pymod/subproc modes (the entry's real seam)
FORCED_ARGS = {
    ('cp', 'dry_run'): ['--dry-run'],
    ('cp', 'shadow_run'): ['--shadow'],
    ('cp', 'live_run'): ['--live'],
    ('me', 'check'): ['check'],
    ('me', 'merge'): ['merge'],
    ('me', 'owners'): ['owners'],
}

# op -> input keys rendered as POSITIONAL args (in order); rest -> --kebab flags
POSITIONAL = {
    ('cp', 'dry_run'): ['work_order'],
    ('cp', 'shadow_run'): ['work_order'],
    ('cp', 'live_run'): ['work_order'],
    ('me', 'check'): ['branch'],
    ('me', 'merge'): ['branch'],
}


def _receipt_id(payload):
    import hashlib
    # LCJ-1 (M8a, 2026-11-20): ensure_ascii=False — raw UTF-8.
    canon = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                       ensure_ascii=False).encode()
    return "adapter-interim:sha256:" + hashlib.sha256(canon).hexdigest()


def _resp(rid, ok, output=None, error=None):
    r = {"id": rid, "ok": ok, "output": output, "error": error,
         "receipt": _receipt_id({"ok": ok, "output": output, "error": error})}
    return r


def _jsonable(o):
    if dataclasses.is_dataclass(o):
        return _jsonable(dataclasses.asdict(o))
    if isinstance(o, (list, tuple)):
        return [_jsonable(x) for x in o]
    if isinstance(o, dict):
        return {str(k): _jsonable(v) for k, v in o.items()}
    if isinstance(o, (str, int, float, bool)) or o is None:
        return o
    return str(o)


# input params that name files: relative values resolve against REPO_ROOT
# (manifests document paths as repo-root-relative).
PATH_PARAMS = {"path", "file", "artifact_path", "work_order", "ledger"}


def _resolve_paths(op_input):
    out = dict(op_input)
    for k in PATH_PARAMS:
        v = out.get(k)
        if isinstance(v, str) and v and not os.path.isabs(v):
            out[k] = os.path.normpath(os.path.join(REPO_ROOT, v))
    return out


def _coerce(coerce_map, op_input):
    """Build dataclass params as <Class>(**dict); everything else passes through."""
    kwargs = dict(op_input)
    for param, dotted in (coerce_map or {}).items():
        if param not in kwargs or not isinstance(kwargs[param], dict):
            continue
        mod_name, cls_name = dotted.rsplit(".", 1)
        cls = getattr(importlib.import_module(mod_name), cls_name)
        kwargs[param] = cls(**kwargs[param])
    return kwargs


def kebab(k):
    return "--" + re.sub(r"_", "-", k)


def handle_call(module_tmpl, func, coerce_map, op_input):
    module = module_tmpl.format(**{k: str(v) for k, v in op_input.items()})
    # template keys are selectors, not function args
    args = {k: v for k, v in op_input.items()
            if "{" + k + "}" not in module_tmpl}
    mod = importlib.import_module(module)
    fn = getattr(mod, func)
    return _jsonable(fn(**_coerce(coerce_map, _resolve_paths(args))))


def handle_subproc(entry, key, op_input):
    positionals = [str(op_input[k]) for k in POSITIONAL.get(key, []) if k in op_input]
    rest = {k: v for k, v in op_input.items() if k not in POSITIONAL.get(key, [])}
    target = os.path.normpath(os.path.join(REPO_ROOT, entry))
    argv = [sys.executable, target] + FORCED_ARGS.get(key, []) + positionals
    for k, v in rest.items():
        if isinstance(v, bool):
            if v:
                argv.append(kebab(k))
        elif isinstance(v, list):
            for item in v:
                argv += [kebab(k), str(item)]
        elif isinstance(v, dict):
            argv += [kebab(k), json.dumps(v)]
        elif v is None:
            continue
        else:
            argv += [kebab(k), str(v)]
    p = subprocess.run(argv, capture_output=True, text=True,
                       timeout=TIMEOUT_SECS, cwd=REPO_ROOT)
    out = {"stdout": p.stdout[-8000:], "stderr": p.stderr[-4000:],
           "exit_code": p.returncode}
    if p.returncode != 0:
        raise RuntimeError("entrypoint exit %d" % p.returncode)
    return out


def handle_pymod(module, key, op_input):
    positionals = [str(op_input[k]) for k in POSITIONAL.get(key, []) if k in op_input]
    rest = {k: v for k, v in op_input.items() if k not in POSITIONAL.get(key, [])}
    argv = [sys.executable, "-m", module] + FORCED_ARGS.get(key, []) + positionals
    for k, v in rest.items():
        if v is None:
            continue
        argv += [kebab(k), str(v)]
    p = subprocess.run(argv, capture_output=True, text=True,
                       timeout=TIMEOUT_SECS, cwd=REPO_ROOT)
    out = {"stdout": p.stdout[-8000:], "stderr": p.stderr[-4000:],
           "exit_code": p.returncode}
    if p.returncode != 0:
        raise RuntimeError("entrypoint exit %d" % p.returncode)
    return out


def handle_statusfile(relpath, op_input):
    p = os.path.normpath(os.path.join(REPO_ROOT, relpath))
    with open(p) as f:
        return {"status_file": relpath, "content": json.load(f)}


def handle(req):
    rid = req.get("id")
    codon, op, op_input = req.get("codon"), req.get("op"), req.get("input") or {}
    if not isinstance(rid, int) or not codon or not op or not isinstance(op_input, dict):
        return _resp(rid, False, error={"verdict": "rejected", "reason": "malformed request"})
    if op == "suspend":
        return _resp(rid, True,
                     output={"checkpoint": "ephemeral",
                             "note": "in-flight op drained; adapter state is ephemeral"})
    if op == "kill":
        return _resp(rid, True,
                     output={"final": True, "note": "final receipt; adapter exiting"})
    key = (codon, op)
    if key not in DISPATCH:
        return _resp(rid, False, error={"verdict": "rejected",
                                       "reason": "unknown op %s/%s" % (codon, op)})
    mode, target, func, coerce_map = DISPATCH[key]
    try:
        if mode == "call":
            output = handle_call(target, func, coerce_map, op_input)
        elif mode == "pymod":
            output = handle_pymod(target, key, op_input)
        elif mode == "subproc":
            output = handle_subproc(target, key, op_input)
        elif mode == "statusfile":
            output = handle_statusfile(target, op_input)
        else:
            return _resp(rid, False, error={"verdict": "rejected",
                                           "reason": "unknown mode %s" % mode})
        return _resp(rid, True, output=output)
    except subprocess.TimeoutExpired:
        return _resp(rid, False, error={"verdict": "timeout",
                                       "reason": "timeout after %ss (suspend-first: host retries)" % TIMEOUT_SECS})
    except Exception as e:
        return _resp(rid, False, error={"verdict": "error",
                                       "reason": "%s: %s" % (type(e).__name__, e)})


def _live_owner(sock_path):
    """True if a live server answers on sock_path (connect probe).

    A connect that succeeds proves a listener owns the path; any OSError
    (ENOENT, ECONNREFUSED, timeout) means no live owner — the file, if
    present, is stale. The probe opens and closes without sending, so the
    owner sees an empty connection and discards it.
    """
    try:
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        s.settimeout(2)
        s.connect(sock_path)
    except OSError:
        return False
    s.close()
    return True


def serve(sock_path):
    # SINGLE-OWNER discipline (Step 5 fix, 2026-11-20): the old code
    # unconditionally unlinked an existing socket file, so a second
    # adapter silently stole the path and orphaned the first (reproduced
    # in lucidota-boot EVIDENCE/step5/sock-repro-BEFORE.log). Now a live
    # owner refuses the start; only a STALE file (no listener) is
    # unlinked. A second instance must use --sock/ORGANELLE_SOCK.
    if os.path.exists(sock_path):
        if _live_owner(sock_path):
            raise SystemExit(
                "refusing to start: a live adapter already owns %s "
                "(single-owner; use --sock or ORGANELLE_SOCK for a second "
                "instance)" % sock_path)
        try:
            os.unlink(sock_path)
        except OSError:
            pass
    srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        srv.bind(sock_path)
    except OSError as e:
        # Simultaneous-start race: probe passed, another adapter bound
        # first. Fail closed with a clear message, not a traceback.
        raise SystemExit("cannot bind %s: %s (another adapter may have "
                         "just started; single-owner)" % (sock_path, e))
    srv.listen(16)
    shutdown = {"flag": False}

    def _stop(signum, frame):
        shutdown["flag"] = True

    signal.signal(signal.SIGTERM, _stop)
    signal.signal(signal.SIGINT, _stop)
    srv.settimeout(1.0)
    while not shutdown["flag"]:
        try:
            conn, _ = srv.accept()
        except socket.timeout:
            continue
        with conn:
            buf = b""
            while True:
                chunk = conn.recv(65536)
                if not chunk:
                    break
                buf += chunk
                while b"\n" in buf:
                    line, buf = buf.split(b"\n", 1)
                    if not line.strip():
                        continue
                    try:
                        resp = handle(json.loads(line))
                    except Exception as e:
                        resp = _resp(None, False, error={"verdict": "rejected",
                                                        "reason": "bad json: %s" % e})
                    conn.sendall((json.dumps(resp) + "\n").encode())
                    if (resp.get("output") or {}).get("final"):
                        shutdown["flag"] = True
                        break
                if shutdown["flag"]:
                    break
    srv.close()
    try:
        os.unlink(sock_path)
    except OSError:
        pass


def main():
    ap = argparse.ArgumentParser(description="Tier-B organelle surface adapter")
    ap.add_argument("--sock", default=os.environ.get("ORGANELLE_SOCK", SOCK_DEFAULT))
    ap.add_argument("--once", action="store_true", help="handle one JSON request from stdin")
    args = ap.parse_args()
    if args.once:
        line = sys.stdin.readline()
        try:
            resp = handle(json.loads(line))
        except Exception as e:
            resp = _resp(None, False, error={"verdict": "rejected",
                                            "reason": "bad json: %s" % e})
        print(json.dumps(resp), flush=True)
        return
    serve(args.sock)


if __name__ == "__main__":
    main()
