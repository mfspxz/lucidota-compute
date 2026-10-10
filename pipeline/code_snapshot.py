"""pipeline.code_snapshot — import-time code-identity snapshot machinery.

STDLIB ONLY. This module must never import a measured pipeline module
(allocate, checks, partition, workorder, driver_dispatch, driver_guards,
flags, worker, ...): it is imported on the FIRST lines of
pipeline/__init__.py, and every ``from pipeline import X`` executes the
package init before the submodule loads. Any measured import here would
defeat the snapshot's purpose (MEDIUM wave18 2026-10-10, batch15).

The snapshot closes the import-vs-seal TOCTOU (wave14/wave16): Python
loads modules at IMPORT time but the tree hash binds SEAL-time bytes --
a swap-restore around the victim's import left the seal-time hash
pristine while tampered code operated. The snapshot is taken at the
earliest moment the package can observe the tree; _pipeline_code_ref
(in driver.py) seals it ALONGSIDE the seal-time digests, and any
import-time vs seal-time mismatch is sealed as code_ref_drift evidence.

Does NOT close the malicious-measurer case (J-019 boundary stands):
the snapshot code itself runs at import and could be tampered
pre-import -- but then the seal-time hash also differs from any honest
baseline, so the tamper remains distinguishable, just not
self-flagged.
"""

from __future__ import annotations

import enum
import functools
import hashlib
import importlib.util
import re
import sys
import types
from pathlib import Path, PosixPath, WindowsPath, \
    PurePosixPath, PureWindowsPath


def _code_ref_files(pdir: Path) -> list:
    """Files whose bytes determine run behavior (MEDIUM wave9 2026-10-10).

    Returns [(rel_path, Path)] with rel_path relative to the compute
    dir. pipeline/*.py is the dispatch/check/worker core; three
    compute-level locations are loaded by path at runtime and were
    invisible to the v1 hash: compute/dispatch.py (the supervision
    protocol worker.py execs at import), compute/envelope.py (the
    receipt envelope pipeline/dispatch.py loads by path), and
    compute/adapters/*.py (the provider-boundary modules
    live_adapters.py loads). pipeline/confusables.txt (the vendored
    UTS-39 table driving denylist/flag matching) is hashed with the
    code as of pipeline-tree/3.
    """
    cdir = pdir.parent
    out = []
    for f in sorted(pdir.glob("*.py")):
        out.append(("pipeline/" + f.name, f))
    cft = pdir / "confusables.txt"
    if cft.is_file():
        # MEDIUM wave12 / batch9-cycle26: the vendored UTS-39 table
        # determines denylist/flag matching behavior -- a swapped table
        # changes what the pipeline refuses. Hashed with the code.
        out.append(("pipeline/confusables.txt", cft))
    for name in ("dispatch.py", "envelope.py"):
        f = cdir / name
        if f.is_file():
            out.append((name, f))
    adir = cdir / "adapters"
    if adir.is_dir():
        for f in sorted(adir.glob("*.py")):
            out.append(("adapters/" + f.name, f))
    return out


def _snapshot_import_time_digests(pdir=None) -> dict:
    """Capture {rel: sha256} of the measured files at import time."""
    pdir = Path(pdir) if pdir is not None else Path(__file__).resolve().parent
    digests: dict[str, str] = {}
    for rel, f in _code_ref_files(pdir):
        try:
            digests[rel] = hashlib.sha256(f.read_bytes()).hexdigest()
        except OSError:
            continue
    return {"pdir": str(pdir.resolve()), "digests": digests}


def _diff_code_ref_digests(seal_digests: dict, import_digests: dict) -> list:
    """Rels whose bytes changed between import and seal.

    Returns sorted ["changed:<rel>", "added:<rel>", "removed:<rel>"].
    Empty list = no drift. Pure function, unit-testable.
    """
    drift: list[str] = []
    for rel, sd in seal_digests.items():
        id_ = import_digests.get(rel)
        if id_ is None:
            drift.append(f"added:{rel}")
        elif id_ != sd:
            drift.append(f"changed:{rel}")
    for rel in import_digests:
        if rel not in seal_digests:
            drift.append(f"removed:{rel}")
    return sorted(drift)


# ---------------------------------------------------------------------------
# Live module-object audit (MEDIUM wave20 2026-10-10, batch17-cycle48)
# ---------------------------------------------------------------------------
#
# The import-time snapshot binds DISK bytes, but Python executes MODULE
# OBJECTS from sys.modules. Wave-20 T1a pre-seeded
# sys.modules["pipeline.checks"] with an in-memory-neutered module loaded
# from pristine bytes (spec_from_file_location + attribute assignment):
# the disk attestation sealed false-clean while neutered code operated.
# This audit binds the executed objects at seal time, two layers:
#
#   1. origin binding: the live object's __spec__.origin must resolve to
#      the measured file (catches substitution from another path, e.g.
#      a tampered copy under /tmp planted under a measured name).
#   2. state binding: a canonical digest of the live namespace must match
#      a fresh exec of the measured disk bytes. Functions/classes by code
#      fingerprint (bytecode + consts + names -- co_filename and line
#      numbers excluded, they are load-path artifacts, not behavior),
#      regexes by (pattern, flags), plain data by canonical repr.
#      Catches in-memory mutation like the wave-20 neutering, where the
#      origin is the pristine path and only the object differs.
#
# Modules are found two ways. Forward: pipeline/<stem>.py is expected in
# sys.modules under its canonical name. Reverse: ANY sys.modules entry
# whose __spec__.origin resolves to a measured file is audited (covers
# path-loaded aliases like worker.py's _supervision_dispatch, and bare
# `import checks` entry points where the package init never ran).
#
# Honesty rules: values that cannot be canonically compared (locks,
# runtime singletons, imported modules, foreign objects) are recorded
# as opaque with their live type tag ("module.qualname"). A name opaque
# on BOTH sides with the SAME type tag is honest unknown, never drift;
# a DIFFERENT type tag across sides is opaque-type-drift (HIGH wave22
# T3c: datetime -> lying subclass). A name opaque on exactly ONE side
# is drift (HIGH wave22 T2e: C-builtin swap; MEDIUM wave22 T3b: added
# opaque names seal as object-added, never silent) -- except the
# allow-listed lazy-init None -> object transition
# (allocate._default_coordinator), which seals as a note. Container /
# scalar / pattern / path dispatch is exact-type: any SUBCLASS is
# opaque (HIGH wave22 T2d: dict subclass with honest items() and lying
# get()). Functions are fingerprinted over the whole __wrapped__ chain
# outermost-first plus __defaults__/__kwdefaults__ and closure cell
# contents (HIGH wave22 T2a/T2b, MEDIUM wave22 T2c). There is no depth
# cap (HIGH wave22 T3a retired it: depth was a smuggling boundary);
# reference cycles are detected by identity along the current path.
# Fresh execs run under a sys.modules save/restore guard because
# executed module-level code may itself touch sys.modules (worker.py
# re-execs compute/dispatch.py at import). The baseline exec
# additionally EVICTS live pipeline.* entries so sibling imports
# re-load pristine bytes from disk instead of inheriting live
# tampering (HIGH wave22 T5a). The audit never raises: an internal
# failure is recorded as drift (fail closed), never as a clean
# attestation.
#
# Residuals: co_firstlineno is excluded from the fingerprint. ORIGIN
# binding detects path-substitution, never content-substitution -- it
# verifies the module's self-reported __spec__.origin string (plus a
# loader-path cross-check), not that the bytes came from there; the
# state binding is the content check. J-019 malicious measurer stands.
#
# STRUCTURAL (HIGH wave22 T4a, batch19-cycle54): the audit is
# point-in-time. It attests the live objects AT SEAL, never "the code
# that executed during the run" -- a tamper -> execute -> restore
# cycle between audits is invisible by construction. Two tripwires
# narrow the window but do not close it: (1) a mid-dispatch live-digest
# recheck (no fresh exec) fails the run on un-restored mid-run
# tampering; (2) run-start object identities are compared at seal --
# canon-identical but identity-changed names seal as
# object-identity-changed (tamper -> re-exec pristine -> restore is
# caught; restoring the IDENTICAL original object is not). Both are
# documented in the receipt's `attests` statement.

# Concrete stdlib path types allowed by the exact-type path branch.
# A PurePath SUBCLASS (attacker-defined, possibly overriding __str__)
# is opaque, never silently comparable.
_PATH_TYPES = (PosixPath, WindowsPath, PurePosixPath, PureWindowsPath)

# (module, name) allow-list for the lazy-init None -> opaque-object
# pattern: the ONLY one-side-opaque transition that seals as a note
# rather than drift (HIGH wave22 T3b, batch19-cycle53). Everything else
# opaque-on-exactly-one-side is drift -- fail closed.
_OPAQUE_NONE_ALLOWLIST = frozenset({
    ("pipeline.allocate", "_default_coordinator"),
})


def _code_fingerprint(code) -> str:
    """Behavior fingerprint of a code object.

    Bytecode + constants (recursively) + names. Excludes co_filename
    and line-number tables: they identify where the code was loaded
    from, not what it does -- the origin check binds the path
    separately, and a load from a symlinked vs resolved path must not
    read as tampering.
    """
    consts = []
    for const in code.co_consts:
        if isinstance(const, types.CodeType):
            consts.append(("code", _code_fingerprint(const)))
        else:
            try:
                consts.append(("const", repr(const)))
            except Exception:
                consts.append(("const", "<unrepr-able>"))
    payload = (
        code.co_argcount,
        code.co_posonlyargcount,
        code.co_kwonlyargcount,
        code.co_nlocals,
        code.co_stacksize,
        code.co_flags,
        code.co_code,
        tuple(consts),
        code.co_names,
        code.co_varnames,
        code.co_freevars,
        code.co_cellvars,
    )
    return hashlib.sha256(repr(payload).encode("utf-8")).hexdigest()


def _safe_repr(v):
    """repr with an honest fallback for exotic values."""
    try:
        return repr(v)
    except Exception:
        return "<unrepr-able>"


def _canon_function(value, _seen):
    """Canonical (text, opaque) for a function: the whole __wrapped__ chain.

    HIGH wave22 (batch19-cycle52): the old code unwrapped __wrapped__
    (up to 8 levels) and fingerprinted only the INNER function -- any
    functools.wraps-style wrapper executed attacker code while
    fingerprinting as the original. The chain is fingerprinted
    outermost-first: the outermost object is what actually executes
    when the namespace name is called. __defaults__/__kwdefaults__
    and closure cell contents join the fingerprint (T2a/T2c): they are
    behavior, and the code object alone does not determine what a
    call does.
    """
    chain = []
    fn = value
    for _ in range(9):  # outermost + up to 8 __wrapped__ hops
        chain.append(fn)
        nxt = getattr(fn, "__wrapped__", None)
        if not isinstance(nxt, types.FunctionType):
            break
        fn = nxt
    parts = []
    opaque = False
    for i, fn in enumerate(chain):
        code = getattr(fn, "__code__", None)
        if code is None:
            parts.append("L%d:<no-code>" % i)
            opaque = True
            continue
        try:
            parts.append("L%d:code:%s" % (i, _code_fingerprint(code)))
        except Exception:
            parts.append("L%d:<unfingerprintable>" % i)
            opaque = True
            continue
        dparts = []
        dopaque = False
        defs = getattr(fn, "__defaults__", None) or ()
        if type(defs) is not tuple:
            dopaque = True
            dparts.append("defaults:<non-tuple>")
        else:
            for d in defs:
                t, o = _canon_value(d, _seen)
                dopaque = dopaque or o
                dparts.append(t)
        kw = getattr(fn, "__kwdefaults__", None) or {}
        if type(kw) is not dict:
            dopaque = True
            dparts.append("kwdefaults:<non-dict>")
        else:
            for k in sorted(kw):
                t, o = _canon_value(kw[k], _seen)
                dopaque = dopaque or o
                dparts.append("%s=%s" % (k, t))
        closure = getattr(fn, "__closure__", None) or ()
        for j, cell in enumerate(closure):
            try:
                contents = cell.cell_contents
            except ValueError:
                dparts.append("cell%d:<empty>" % j)
                continue
            t, o = _canon_value(contents, _seen)
            dopaque = dopaque or o
            dparts.append("cell%d:%s" % (j, t))
        parts.append("L%d:state:(%s)" % (i, ",".join(dparts)))
        opaque = opaque or dopaque
    return ("fn(" + "|".join(parts) + ")", opaque)


def _canon_value(value, _seen=frozenset()):
    """Canonical (text, opaque) for one module-namespace value.

    opaque=True: not honestly comparable -- recorded, never drift,
    EXCEPT the type tag is still compared across sides (HIGH wave22,
    batch19-cycle53): a both-sides-opaque name whose TYPE differs is
    drift, and a name opaque on exactly one side is drift unless it is
    an allow-listed lazy-init (None -> object) transition.

    Exact-type dispatch (HIGH wave22 T2d, batch19-cycle53): isinstance
    trusts the SUBCLASS's methods -- a dict subclass with an honest
    items() and a lying get() canon'd identically to the original
    while runtime lookups returned attacker values. Containers,
    scalars, patterns and paths now dispatch on exact type; any
    subclass is opaque (type-tagged), never silently comparable.

    No depth cap (HIGH wave22 T3a, batch19-cycle54): the cap was a
    smuggling boundary -- a name nested 7+ deep went opaque on the
    live side only and was excluded from BOTH sides, so deep leaves
    were freely tamperable. Cycles are detected by identity along
    the current path instead; pathological depth fails closed via
    the per-name guard in _module_state_digest (RecursionError ->
    <canon-error:...> type tag, which drifts asymmetrically).
    """
    if value is None or type(value) in (str, int, float, bool, bytes):
        # Exact type: a str/int subclass overriding __repr__ would lie
        # through repr(). Subclasses fall through to opaque below.
        return (repr(value), False)
    if type(value) is re.Pattern:
        return ("re:%r:%d" % (value.pattern, value.flags), False)
    if type(value) in _PATH_TYPES:
        return ("path:%s" % str(value), False)
    if isinstance(value, types.FunctionType):
        # Whole-chain fingerprint (HIGH wave22, batch19-cycle52) -- see
        # _canon_function. The outermost object is what executes.
        if id(value) in _seen:
            return ("<cycle>", True)
        return _canon_function(value, _seen | {id(value)})
    if type(value) is functools.partial:
        fc, fo = _canon_value(value.func, _seen)
        ac, ao = _canon_value(value.args or (), _seen)
        kc, ko = _canon_value(value.keywords or {}, _seen)
        return ("partial(%s,%s,%s)" % (fc, ac, kc), fo or ao or ko)
    if isinstance(value, type):
        parts = []
        opaque = False
        for attr in sorted(vars(value)):
            if attr.startswith("__") and attr.endswith("__"):
                continue
            sub = vars(value)[attr]
            sub = getattr(sub, "__func__", sub)  # staticmethod/classmethod
            text, sub_opaque = _canon_value(sub, _seen)
            opaque = opaque or sub_opaque
            parts.append("%s=%s" % (attr, text))
        return ("class:{" + ",".join(parts) + "}", opaque)
    if isinstance(value, enum.Enum):
        text, sub_opaque = _canon_value(value.value, _seen)
        return ("enum(%s)" % text, sub_opaque)
    if isinstance(value, (tuple, list)):
        if type(value) not in (tuple, list):
            return ("<opaque:subclass:%s>" % type(value).__qualname__, True)
        if id(value) in _seen:
            return ("<cycle>", True)
        _seen = _seen | {id(value)}
        items = []
        opaque = False
        for item in value:
            text, sub_opaque = _canon_value(item, _seen)
            opaque = opaque or sub_opaque
            items.append(text)
        bracket = ("[", "]") if type(value) is list else ("(", ")")
        return (bracket[0] + ",".join(items) + bracket[1], opaque)
    if isinstance(value, dict):
        if type(value) is not dict:
            return ("<opaque:subclass:%s>" % type(value).__qualname__, True)
        if id(value) in _seen:
            return ("<cycle>", True)
        _seen = _seen | {id(value)}
        items = []
        opaque = False
        # dict.items(value): C-level call -- bypasses subclass overrides
        # AND instance-attribute shadowing of .items on exact dicts.
        for k, v in dict.items(value):
            kt, ko = _canon_value(k, _seen)
            vt, vo = _canon_value(v, _seen)
            opaque = opaque or ko or vo
            items.append(kt + ":" + vt)
        return ("{" + ",".join(items) + "}", opaque)
    if isinstance(value, (set, frozenset)):
        if type(value) not in (set, frozenset):
            return ("<opaque:subclass:%s>" % type(value).__qualname__, True)
        if id(value) in _seen:
            return ("<cycle>", True)
        _seen = _seen | {id(value)}
        items = []
        opaque = False
        for item in value:
            text, sub_opaque = _canon_value(item, _seen)
            opaque = opaque or sub_opaque
            items.append(text)
        return ("set(" + ",".join(sorted(items)) + ")", opaque)
    return ("<opaque:%s.%s>" % (type(value).__module__,
                               type(value).__qualname__), True)


def _module_state_digest(mod):
    """(digest, opaque, opaque_types, ids) for a live module's namespace.

    digest maps name -> canonical text for comparable values; opaque
    lists names not honestly comparable; opaque_types maps opaque name
    -> "module.qualname" of the live type (compared across sides: a
    type change on an opaque name is drift, HIGH wave22 T3c); ids maps
    comparable name -> id(value) (restore-shaped discontinuity
    detection, HIGH wave22 T4a structural, batch19-cycle54).
    Skips dunder attributes and imported modules. A per-name canon
    failure seals as opaque with a <canon-error:...> type tag -- an
    asymmetric failure then drifts via the type-tag rule, never
    false-cleans.
    """
    digest = {}
    opaque = []
    otypes = {}
    ids = {}
    namespace = getattr(mod, "__dict__", None) or {}
    for name in sorted(namespace):
        if name.startswith("__") and name.endswith("__"):
            continue
        value = namespace[name]
        if isinstance(value, types.ModuleType):
            continue
        try:
            text, is_opaque = _canon_value(value)
        except Exception as exc:  # fail-closed per name, never false-clean
            opaque.append(name)
            otypes[name] = "<canon-error:%s>" % type(exc).__name__
            continue
        if is_opaque:
            opaque.append(name)
            otypes[name] = "%s.%s" % (type(value).__module__,
                                      type(value).__qualname__)
        else:
            digest[name] = text
            ids[name] = id(value)
    return digest, opaque, otypes, ids


def _digest_sha256(digest):
    """Content hash of a name -> canonical-text digest (sorted, stable)."""
    h = hashlib.sha256()
    for k in sorted(digest):
        h.update(k.encode("utf-8"))
        h.update(b"\x00")
        h.update(digest[k].encode("utf-8"))
        h.update(b"\x00")
    return h.hexdigest()


def _loader_origin(mod):
    """Resolved path the module's LOADER loaded from, or None.

    Cross-checks the self-reported __spec__.origin (LOW wave22,
    batch19-cycle54): origin binding verifies the CLAIMED path, never
    that the bytes came from there. A loader whose path disagrees
    with the spec origin seals as origin-loader-mismatch drift.
    Documented limit: this still trusts the loader object, which an
    in-process attacker can also forge -- origin detects
    path-substitution, never content-substitution (the state binding
    is the content check).
    """
    try:
        loader = getattr(mod, "__loader__", None)
        path = getattr(loader, "path", None)
        if not path or path in ("built-in", "frozen"):
            return None
        return str(Path(path).resolve())
    except Exception:
        return None


def _module_origin(mod):
    """Resolved __spec__.origin of a module, or None when unbound."""
    try:
        spec = getattr(mod, "__spec__", None)
        origin = getattr(spec, "origin", None)
        if not origin or origin in ("built-in", "frozen"):
            return None
        return str(Path(origin).resolve())
    except Exception:
        return None


def _fresh_module_namespace(path, modname):
    """Exec the file at path in a fresh namespace named modname.

    Does not touch sys.modules itself; callers must use
    _exec_baseline_guarded because executed module-level code may.
    """
    spec = importlib.util.spec_from_file_location(modname, str(path))
    if spec is None or spec.loader is None:
        raise ValueError("no loader for %s" % path)
    mod = importlib.util.module_from_spec(spec)
    # The fresh module must be visible in sys.modules under its own
    # name DURING exec: dataclasses and other decorators resolve
    # sys.modules[cls.__module__] at class-creation time, and the
    # baseline eviction in _exec_baseline_guarded removed the live
    # entry. Its save/restore undoes this insertion (evicted names are
    # restored to the live objects; never-seen names are dropped).
    sys.modules[modname] = mod
    try:
        spec.loader.exec_module(mod)
    except BaseException:
        sys.modules.pop(modname, None)
        raise
    return mod


def _exec_baseline_guarded(path, modname):
    """Fresh-exec baseline with sys.modules save/restore.

    Executed module-level code can mutate sys.modules (worker.py
    re-execs compute/dispatch.py at import under a private name); the
    audit must not leave that mutation behind.

    HIGH wave22 T5a (batch19-cycle54): the baseline must be
    independent of live state. `from pipeline.checks import X` at the
    top of a measured file would otherwise resolve from LIVE
    sys.modules, laundering a tampered live object into the
    "pristine" baseline so both sides audit clean. Evict live
    pipeline.* entries for the duration of the exec: sibling imports
    then re-load pristine bytes from disk via the normal import
    system. The save/restore below undoes the eviction (evicted keys
    are in `before`; pristine re-imports are new keys and are
    dropped).
    """
    before = dict(sys.modules)
    for key in list(sys.modules):
        if key == "pipeline" or key.startswith("pipeline.") or key == modname:
            del sys.modules[key]
    try:
        return _fresh_module_namespace(path, modname)
    finally:
        for key in [k for k in sys.modules if k not in before]:
            try:
                del sys.modules[key]
            except KeyError:
                pass
        for key, val in before.items():
            if sys.modules.get(key) is not val:
                sys.modules[key] = val


def _audit_live_modules(pdir=None, seal_digests=None):
    """Audit live sys.modules objects against measured disk files.

    Returns {"drift": [...], "audited": [...], "not_loaded": [...],
    "opaque": {module: [names]}, "notes": [...]}. drift entries look
    like "origin-mismatch:pipeline.checks ...",
    "object-drift:pipeline.checks._CONFUSABLE_SKELETON",
    "object-added:...", "object-removed:...",
    "baseline-exec-failed:...". Never raises.
    """
    result = {"drift": [], "audited": [], "not_loaded": [],
              "opaque": {}, "notes": []}
    try:
        pdir = Path(pdir).resolve() if pdir is not None \
            else Path(__file__).resolve().parent
        measured = {}
        for rel, f in _code_ref_files(pdir):
            try:
                measured[str(Path(f).resolve())] = rel
            except OSError:
                continue
        # Forward: pipeline/<stem>.py expected under its canonical name.
        # Test modules are never executed by a run; pytest's assertion
        # rewriting changes their bytecode, so they are excluded from
        # the object audit (their disk bytes are still snapshotted).
        def _is_test_rel(rel):
            base = rel.rsplit("/", 1)[-1]
            stem = base[:-3] if base.endswith(".py") else base
            return stem.startswith("test_") or stem.endswith("_test")

        targets = {}
        for pathstr, rel in measured.items():
            if rel.startswith("pipeline/") and rel.endswith(".py"):
                if _is_test_rel(rel):
                    continue
                stem = rel[len("pipeline/"):-len(".py")]
                targets["pipeline." + stem] = pathstr
        # Reverse: any loaded module whose origin is a measured file
        # (path-loaded aliases, bare-import entry points) -- same test
        # exclusion.
        for name, mod in list(sys.modules.items()):
            if name in targets:
                continue
            origin = _module_origin(mod)
            if origin and origin in measured and not _is_test_rel(measured[origin]):
                targets[name] = origin
        for name in sorted(targets):
            expected = targets[name]
            mod = sys.modules.get(name)
            if mod is None:
                result["not_loaded"].append(name)
                continue
            origin = _module_origin(mod)
            if origin is None:
                result["notes"].append("no-origin:" + name)
            elif origin != expected:
                result["drift"].append(
                    "origin-mismatch:%s loaded-from=%s measured=%s"
                    % (name, origin, expected))
                continue
            # LOW wave22 (batch19-cycle54): cross-check the self-reported
            # origin against the loader's path -- they must agree.
            loader_origin = _loader_origin(mod)
            if (origin is not None and loader_origin is not None
                    and loader_origin != origin):
                result["drift"].append(
                    "origin-loader-mismatch:%s spec-origin=%s loader-path=%s"
                    % (name, origin, loader_origin))
            # Canonical fresh name for pipeline/ files so relative
            # imports resolve even on bare-import entry points.
            rel = measured[expected]
            fresh_name = name
            if rel.startswith("pipeline/") and rel.endswith(".py"):
                fresh_name = "pipeline." + rel[len("pipeline/"):-len(".py")]
            try:
                fresh = _exec_baseline_guarded(expected, fresh_name)
            except Exception as exc:
                result["drift"].append(
                    "baseline-exec-failed:%s (%s: %s)"
                    % (name, type(exc).__name__, exc))
                continue
            live_digest, live_opaque, live_otypes, _ = \
                _module_state_digest(mod)
            fresh_digest, fresh_opaque, fresh_otypes, _ = \
                _module_state_digest(fresh)
            live_opaque_s = set(live_opaque)
            fresh_opaque_s = set(fresh_opaque)
            opaque_names = live_opaque_s | fresh_opaque_s
            if opaque_names:
                result["opaque"][name] = sorted(opaque_names)
            # HIGH wave22 (batch19-cycle53): opacity is no longer a
            # blanket exemption. Both-sides-opaque compares type tags
            # (T3c: datetime -> lying subclass drifts). One-side-opaque
            # is drift (T2e: C-builtin swap; T3b: added opaque names
            # seal as object-added, never silent) -- except the
            # allow-listed lazy-init None -> object transition, which
            # seals as a note.
            for attr in sorted(set(live_digest) | set(fresh_digest)
                               | live_opaque_s | fresh_opaque_s):
                tag = "%s.%s" % (name, attr)
                in_ld = attr in live_digest
                in_fd = attr in fresh_digest
                in_lo = attr in live_opaque_s
                in_fo = attr in fresh_opaque_s
                if in_ld and in_fd:
                    if live_digest[attr] != fresh_digest[attr]:
                        result["drift"].append("object-drift:" + tag)
                elif in_lo and in_fo:
                    # Same file exec'd under two names (bare `prompts`
                    # vs `pipeline.prompts`) reports different
                    # __module__ for the same class: normalize the live
                    # tag's audited-module prefix to the fresh name
                    # before comparing. A genuine swap (different
                    # qualname or different defining module) still
                    # drifts.
                    ltag = live_otypes[attr]
                    prefix = name + "."
                    if ltag.startswith(prefix):
                        ltag = fresh_name + ltag[len(name):]
                    if ltag != fresh_otypes[attr]:
                        result["drift"].append(
                            "opaque-type-drift:%s live=%s fresh=%s"
                            % (tag, live_otypes[attr], fresh_otypes[attr]))
                elif in_ld and in_fo:
                    if (live_digest[attr] == "None"
                            and (name, attr) in _OPAQUE_NONE_ALLOWLIST):
                        result["notes"].append(
                            "opaque-none-transition:" + tag)
                    else:
                        result["drift"].append("object-drift:" + tag)
                elif in_lo and in_fd:
                    if (fresh_digest[attr] == "None"
                            and (name, attr) in _OPAQUE_NONE_ALLOWLIST):
                        result["notes"].append(
                            "opaque-none-transition:" + tag)
                    else:
                        result["drift"].append("object-drift:" + tag)
                elif in_ld or in_lo:
                    result["drift"].append("object-added:" + tag)
                else:
                    result["drift"].append("object-removed:" + tag)
            result["audited"].append(name)
    except Exception as exc:  # fail-closed containment, never false-clean
        result["drift"].append("audit-error:%s: %s"
                              % (type(exc).__name__, exc))
    result["drift"] = sorted(set(result["drift"]))[:64]
    result["audited"] = sorted(set(result["audited"]))
    result["not_loaded"] = sorted(set(result["not_loaded"]))
    result["notes"] = sorted(set(result["notes"]))
    return result
