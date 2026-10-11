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
from hashlib import sha256 as _sha256  # HIGH wave24 (batch21-cycle59):
# code_snapshot's hash primitive is bound at IMPORT. hashlib.sha256 is
# looked up at call time everywhere else -- rebinding it pre-run made
# every _code_fingerprint identical and blinded the code layer. The
# bound reference below is unaffected by later rebinding; the audit
# additionally seals "hash-primitive-rebound" drift when it detects
# the swap (fail-closed, not just immune).
import importlib.util
import re
import sys
import threading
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
            digests[rel] = _sha256(f.read_bytes()).hexdigest()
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
#      a fresh exec of the measured disk bytes. Functions by code
#      fingerprint (bytecode + consts + names + the __globals__ values
#      the code actually reads -- HIGH wave24: same code object under
#      evil globals canon'd identical) plus __defaults__/__kwdefaults__
#      /closure over the whole __wrapped__ chain; classes by attr canon
#      plus the METACLASS's attr canon (HIGH wave24: evil-metaclass
#      recreation invisible) with __func__ unwrapped only for exact
#      staticmethod/classmethod (HIGH wave24: forged descriptors canon
#      honest while __get__ serves evil); regexes by (pattern, flags),
#      plain data by canonical repr. Catches in-memory mutation like
#      the wave-20 neutering, where the origin is the pristine path
#      and only the object differs. The hash primitive itself is bound
#      at import (MEDIUM wave24: hashlib.sha256 rebind blinded the
#      code layer) and a rebind seals hash-primitive-rebound drift.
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
# T3c: datetime -> lying subclass). HIGH wave24 (batch21-cycle59): the
# tag is two writable strings, so both-sides-opaque ALSO compares the
# type's non-dunder attr canon (a forged "_thread.lock" drifts on attr
# canon with a perfect tag), and security-surface bindings
# (_OPAQUE_TYPE_PINS, e.g. allocate._default_lock) are verified by
# EXACT type identity against the import-time-pinned reference, never
# the tag. A name opaque on exactly ONE side
# is drift (HIGH wave22 T2e: C-builtin swap; MEDIUM wave22 T3b: added
# opaque names seal as object-added, never silent) -- except the
# allow-listed lazy-init None -> object transition
# (allocate._default_coordinator), which seals as a note ONLY when the
# arriving object's type canons identically to the fresh module's
# expected type (MEDIUM wave24: the old shape-only check let an evil
# coordinator seal as a note while _default() served it -- now
# object-type-mismatch drift). Container /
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
# recheck (no fresh exec) at a run_id-seeded point -- MEDIUM wave24:
# the old deterministic midpoint was observable, handing the attacker
# the whole second half on a schedule -- fails the run on un-restored
# mid-run tampering; (2) run-start object identities are compared at seal --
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
#
# MEDIUM wave24 (batch21-cycle59): the value is the EXPECTED TYPE's
# attribute name on the FRESH module, not a bare membership flag. The
# old frozenset authenticated the transition SHAPE -- any evil object
# sealed as a note while _default() served it. Now the arriving
# object's type must canon identically to the fresh module's expected
# type (QuotaCoordinator from pristine bytes); anything else is
# object-type-mismatch drift.
_OPAQUE_NONE_ALLOWLIST = {
    ("pipeline.allocate", "_default_coordinator"): "QuotaCoordinator",
}

# Security-surface opaque bindings: (module, name) -> expected type
# object, pinned at code_snapshot import (the trust root: first lines
# of pipeline/__init__, before any measured module or attacker code
# loads). HIGH wave24 (batch21-cycle59): the both-sides-opaque rule
# compared __module__/__qualname__ -- both writable strings, so a
# forged no-op lock printed exactly "_thread.lock" and sealed clean
# while mutual exclusion was gone. Pinned names are verified by EXACT
# type identity against the pinned reference, never the tag strings.
# A legitimate change to the binding's type must update this table
# alongside -- a silent type change here is drift by design.
_OPAQUE_TYPE_PINS: dict = {}


def _pin_opaque_type(modname, attr, ref_type):
    _OPAQUE_TYPE_PINS[(modname, attr)] = ref_type


try:
    _pin_opaque_type("pipeline.allocate", "_default_lock",
                     type(threading.Lock()))
except Exception:
    pass


# Loader-identity names: never part of the __globals__ fingerprint.
# They legitimately differ between aliased execs of the same file and
# rebinding them changes nothing the function does.
_GLOBAL_IDENTITY_SKIP = frozenset({
    "__name__", "__doc__", "__package__", "__loader__",
    "__spec__", "__file__", "__cached__", "__builtins__",
    "__module__", "__qualname__", "__annotations__",
})


# Metaclass dunders that intercept instance creation: included in the
# metaclass attr canon (HIGH wave24, batch21-cycle58). All other
# dunders stay skipped.
_META_BEHAVIOR_DUNDERS = frozenset({"__call__", "__new__", "__init__"})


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
    return _sha256(repr(payload).encode("utf-8")).hexdigest()


def _canon_function(value, _seen, _memo):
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

    _memo is the per-digest canon memo (see _canon_value); it is
    threaded through, never module-global.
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
                t, o = _canon_value(d, _seen, _memo)
                dopaque = dopaque or o
                dparts.append(t)
        kw = getattr(fn, "__kwdefaults__", None) or {}
        if type(kw) is not dict:
            dopaque = True
            dparts.append("kwdefaults:<non-dict>")
        else:
            for k in sorted(kw):
                t, o = _canon_value(kw[k], _seen, _memo)
                dopaque = dopaque or o
                dparts.append("%s=%s" % (k, t))
        closure = getattr(fn, "__closure__", None) or ()
        for j, cell in enumerate(closure):
            try:
                contents = cell.cell_contents
            except ValueError:
                dparts.append("cell%d:<empty>" % j)
                continue
            t, o = _canon_value(contents, _seen, _memo)
            dopaque = dopaque or o
            dparts.append("cell%d:%s" % (j, t))
        parts.append("L%d:state:(%s)" % (i, ",".join(dparts)))
        # HIGH wave24 (batch21-cycle58): fingerprint the namespace the
        # code executes against. types.FunctionType(same_code,
        # evil_globals) rebinds with a byte-identical code object while
        # every global the function reads resolves attacker-controlled --
        # bytecode is not behavior when the namespace is swapped. Only
        # co_names actually read from globals are bound (bounded,
        # precise). Loader-identity names (__name__, __spec__, ...) are
        # skipped: they legitimately differ between aliased execs of the
        # same file (bare `prompts` vs `pipeline.prompts`) and rebinding
        # them changes nothing the function does. Modules are skipped
        # (identity, not behavior -- consistent with
        # _module_state_digest). Opaque globals (locks, singletons,
        # foreign objects) are skipped too: they are audited at module
        # level (one-side-opaque rule, type pins), and including them
        # would poison comparability -- every function touching a lock
        # would go opaque -- while their tags carry __module__ strings
        # that differ under aliased execs.
        gparts = []
        g = getattr(fn, "__globals__", None)
        if type(g) is dict:
            for gn in sorted(set(getattr(code, "co_names", ())) & set(g)):
                if gn in _GLOBAL_IDENTITY_SKIP:
                    continue
                gv = g[gn]
                if isinstance(gv, types.ModuleType):
                    continue
                try:
                    t, o = _canon_value(gv, _seen, _memo)
                except Exception:
                    continue
                if o:
                    continue
                gparts.append("%s=%s" % (gn, t))
        parts.append("L%d:globals:(%s)" % (i, ",".join(gparts)))
        opaque = opaque or dopaque
    return ("fn(" + "|".join(parts) + ")", opaque)


def _canon_value(value, _seen=frozenset(), _memo=None):
    """Canonical (text, opaque) for one module-namespace value.

    Memoized wrapper (HIGH wave24, batch21-cycle61): canonization is
    memoized by id(value) within a single top-level walk. Cycle
    detection stays per-path via _seen; only results whose text
    contains no "<cycle>" marker are memoized, and those are provably
    path-independent (a re-entrant visit through any traversed edge
    always emits "<cycle>", so a cycle-free text could not have met
    _seen on any path). The memo holds a strong reference to each
    value so ids cannot be recycled mid-walk by transient temporaries
    (e.g. the `{}` in `value.keywords or {}`). The memo is scoped to
    one _module_state_digest call -- created there and passed through,
    never module-global. Direct callers get a fresh per-call memo.
    """
    if _memo is None:
        _memo = {}
    key = id(value)
    hit = _memo.get(key)
    if hit is not None:
        return (hit[1], hit[2])
    text, opaque = _canon_value_uncached(value, _seen, _memo)
    if "<cycle>" not in text:
        _memo[key] = (value, text, opaque)
    return (text, opaque)


def _canon_value_uncached(value, _seen, _memo):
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
        return _canon_function(value, _seen | {id(value)}, _memo)
    if type(value) is functools.partial:
        fc, fo = _canon_value(value.func, _seen, _memo)
        ac, ao = _canon_value(value.args or (), _seen, _memo)
        kc, ko = _canon_value(value.keywords or {}, _seen, _memo)
        return ("partial(%s,%s,%s)" % (fc, ac, kc), fo or ao or ko)
    if isinstance(value, type):
        if id(value) in _seen:
            return ("<cycle>", True)
        _seen = _seen | {id(value)}
        parts = []
        opaque = False
        for attr in sorted(vars(value)):
            if attr.startswith("__") and attr.endswith("__"):
                continue
            sub = vars(value)[attr]
            # HIGH wave24 (batch21-cycle58): only unwrap __func__ for
            # EXACT staticmethod/classmethod. The old
            # getattr(sub, "__func__", sub) trusted an attacker-settable
            # attribute: a forged descriptor exposing an innocent
            # __func__ while __get__ serves evil canon'd identically to
            # the honest method. Any other object carrying __func__
            # seals the whole class opaque (type-tagged) -- it drifts
            # via the one-side-opaque rule instead of canon-matching.
            if type(sub) in (staticmethod, classmethod):
                sub = sub.__func__
            elif hasattr(sub, "__func__"):
                return ("<opaque:descriptor:%s.%s>"
                        % (type(sub).__module__,
                           type(sub).__qualname__), True)
            text, sub_opaque = _canon_value(sub, _seen, _memo)
            opaque = opaque or sub_opaque
            parts.append("%s=%s" % (attr, text))
        # HIGH wave24 (batch21-cycle58): the metaclass builds every
        # instance -- it is behavior, and it was completely outside the
        # fingerprint. Recreating a class with an evil metaclass and
        # identical attrs canon'd byte-identical. The metaclass's attrs
        # join the canon as TEXT (their opaqueness is not propagated:
        # type's own attrs are C descriptors, which would otherwise
        # make every class opaque and destroy comparability). An evil
        # __call__/__new__/__init__ -- the instantiation interception
        # points -- then drifts on attr canon even with identical class
        # attrs. Behavior dunders are included; the rest stay skipped.
        # Attrs, not the __module__/__qualname__ tag: tags are writable
        # strings (wave24 T2b) and the tag's module prefix shifts under
        # aliased execs (bare `prompts` vs `pipeline.prompts`).
        mparts = []
        for mattr in sorted(vars(type(value))):
            is_dunder = mattr.startswith("__") and mattr.endswith("__")
            if is_dunder and mattr not in _META_BEHAVIOR_DUNDERS:
                continue
            msub = vars(type(value))[mattr]
            if type(msub) in (staticmethod, classmethod):
                msub = msub.__func__
            try:
                text, _ = _canon_value(msub, _seen, _memo)
            except Exception:
                text = "<meta-canon-error>"
            mparts.append("%s=%s" % (mattr, text))
        parts.append("metaclass={%s}" % ",".join(mparts))
        return ("class:{" + ",".join(parts) + "}", opaque)
    if isinstance(value, enum.Enum):
        text, sub_opaque = _canon_value(value.value, _seen, _memo)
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
            text, sub_opaque = _canon_value(item, _seen, _memo)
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
            kt, ko = _canon_value(k, _seen, _memo)
            vt, vo = _canon_value(v, _seen, _memo)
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
            text, sub_opaque = _canon_value(item, _seen, _memo)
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
    # HIGH wave24 (batch21-cycle61): one canon memo per digest walk.
    # Shared substructures across namespace names (and diamond-shared
    # values within one name) are canon'd once; the memo dies with
    # this call, so repeated in-process runs never reuse stale ids.
    _memo = {}
    for name in sorted(namespace):
        if name.startswith("__") and name.endswith("__"):
            continue
        value = namespace[name]
        if isinstance(value, types.ModuleType):
            continue
        try:
            text, is_opaque = _canon_value(value, _memo=_memo)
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


def _type_attr_canon(t):
    """Canon text of a type's non-dunder attrs, or None when uncanonable.

    Used by the both-sides-opaque rule (HIGH wave24, batch21-cycle59):
    the __module__/__qualname__ tag is two writable strings, so a
    forged class can match the tag exactly. The attr canon binds what
    the type DOES -- a no-op lock forged as "_thread.lock" drifts on
    attr canon even with a perfect tag. None (rather than a guess)
    when the type cannot be canon'd; callers fall back to the tag.
    """
    try:
        text, _ = _canon_value(t)
        return text
    except Exception:
        return None


def _drift_severity(entry):
    """Evidence rank for the drift cap (LOW wave24, batch21-cycle60).

    The audit seals at most 64 drift entries. The old alphabetical
    truncation let 70 junk object-added names push the REAL
    object-drift entry off the sealed evidence -- fail-closed was
    preserved (the run still failed) but forensics degraded. Entries
    now sort by severity class first: the entries that name actual
    tampering always survive the cap; object-added floods truncate
    among themselves.
    """
    for prefixes, rank in (
        (("origin-mismatch:", "origin-loader-mismatch:",
          "baseline-exec-failed:", "audit-error:",
          "hash-primitive-rebound:", "midrun-object-drift:"), 0),
        (("object-drift:", "opaque-type-drift:",
          "opaque-type-pin-drift:", "object-identity-changed:",
          "object-type-mismatch:"), 1),
        (("object-removed:",), 2),
        (("object-added:",), 3),
    ):
        if entry.startswith(prefixes):
            return rank
    return 4


def _truncate_drift(entries):
    return sorted(set(entries),
                  key=lambda e: (_drift_severity(e), e))[:64]


def _digest_sha256(digest):
    """Content hash of a name -> canonical-text digest (sorted, stable)."""
    h = _sha256()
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
        # MEDIUM wave24 (batch21-cycle59): the canon's hash primitive is
        # bound at import (_sha256), so a hashlib.sha256 rebind cannot
        # blind the code layer anymore -- but the rebind itself is
        # tampering with the measurer's dependencies. Seal it as its
        # own drift entry (fail-closed), never silently immune.
        if hashlib.sha256 is not _sha256:
            result["drift"].append("hash-primitive-rebound:hashlib.sha256")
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
                    #
                    # HIGH wave24 (batch21-cycle59): the tag is two
                    # writable strings -- a forged class prints exactly
                    # "_thread.lock" and sealed clean. Pinned
                    # security-surface bindings are verified by EXACT
                    # type identity against the import-time reference,
                    # never the tag. All other both-sides-opaque names
                    # additionally compare the TYPE's non-dunder attr
                    # canon: a forged class drifts on attr canon even
                    # when the tag matches (and the alias-exec case
                    # stays clean, because attr canon carries no
                    # __module__ strings).
                    live_ns = getattr(mod, "__dict__", None) or {}
                    fresh_ns = getattr(fresh, "__dict__", None) or {}
                    live_val = live_ns.get(attr)
                    fresh_val = fresh_ns.get(attr)
                    pin = _OPAQUE_TYPE_PINS.get((fresh_name, attr))
                    if pin is not None:
                        if (type(live_val) is not pin
                                or type(fresh_val) is not pin):
                            result["drift"].append(
                                "opaque-type-pin-drift:%s live-type=%s.%s" % (
                                    tag, type(live_val).__module__,
                                    type(live_val).__qualname__))
                    else:
                        ltag = live_otypes[attr]
                        prefix = name + "."
                        if ltag.startswith(prefix):
                            ltag = fresh_name + ltag[len(name):]
                        drifted = ltag != fresh_otypes[attr]
                        ltc = _type_attr_canon(type(live_val))
                        ftc = _type_attr_canon(type(fresh_val))
                        if ((ltc is None) != (ftc is None)
                                or (ltc is not None and ltc != ftc)):
                            drifted = True
                        if drifted:
                            result["drift"].append(
                                "opaque-type-drift:%s live=%s fresh=%s"
                                % (tag, live_otypes[attr],
                                   fresh_otypes[attr]))
                elif in_ld and in_fo:
                    if (live_digest[attr] == "None"
                            and (fresh_name, attr) in _OPAQUE_NONE_ALLOWLIST):
                        result["notes"].append(
                            "opaque-none-transition:" + tag)
                    else:
                        result["drift"].append("object-drift:" + tag)
                elif in_lo and in_fd:
                    # MEDIUM wave24 (batch21-cycle59): the allow-list
                    # used to authenticate the transition SHAPE -- any
                    # evil object sealed as a note while _default()
                    # served it. Now the arriving object's TYPE must
                    # canon identically to the fresh module's expected
                    # type (pristine bytes); anything else is
                    # object-type-mismatch drift.
                    expected = _OPAQUE_NONE_ALLOWLIST.get((fresh_name, attr))
                    if (fresh_digest[attr] == "None"
                            and expected is not None
                            and hasattr(fresh, expected)):
                        live_val = (getattr(mod, "__dict__", None)
                                    or {}).get(attr)
                        try:
                            live_t = type(live_val)
                            exp_t = getattr(fresh, expected)
                            lt_canon, _ = _canon_value(live_t)
                            ft_canon, _ = _canon_value(exp_t)
                            # Both must hold: canon alone is insufficient
                            # (an empty class canons identically to
                            # `object`), and the name alone is
                            # insufficient (__qualname__ is forgeable) --
                            # together they bind the expected type.
                            type_ok = (
                                lt_canon == ft_canon
                                and getattr(live_t, "__qualname__", None)
                                == expected)
                        except Exception:
                            type_ok = False
                        if type_ok:
                            result["notes"].append(
                                "opaque-none-transition:" + tag)
                        else:
                            result["drift"].append(
                                "object-type-mismatch:%s expected=%s.%s"
                                % (tag, name, expected))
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
    result["drift"] = _truncate_drift(result["drift"])
    result["audited"] = sorted(set(result["audited"]))
    result["not_loaded"] = sorted(set(result["not_loaded"]))
    result["notes"] = sorted(set(result["notes"]))
    return result
