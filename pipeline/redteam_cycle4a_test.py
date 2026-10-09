"""Red-team cycle 4A vs ~/workspace/compute/pipeline/.

Target: the driver --live adapter injection surface --
``driver._load_cli_adapter`` (importlib.import_module on operator-supplied
``MODULE:CLASS`` specs), the runtime ``adapter.execute`` contract in
``worker.run_unit``, the ``live_adapters.GeminiDirectAdapter`` fake seam,
and sys.modules cache behavior.

0 real provider calls: every test uses synthetic hostile modules on a
tmp sys.path, direct hostile classes, or an injected fake ``_generate``.

Naming: t_ = behavior lock (verified deterministic, must keep holding).
rt4a_ = attack. A test documenting a KNOWN UNFIXED defect says so in its
docstring with the finding id; the suite stays green and the defect is
pinned until the owning lane fixes it.

driver.py / live_adapters.py were OFF-LIMITS in cycle 4 (concurrent lane
had uncommitted work there): defects in them were recorded, not fixed.
Cycle 5 (this lane) fixed them: C4A-001 (BaseException from adapter
instantiation -> AdapterSpecError), C4A-003 (provider exception ->
AdapterError + "error" usage line), C4A-004 (non-dict payload ->
AdapterError + "error" usage line). The pinning tests below now assert
the FIXED behavior.
worker.py C4A-002 (BaseException escape from adapter.execute) was fixed
in cycle 4; its tests lock the fixed behavior.
"""

import json
import sys
import types
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))

import driver
from driver import AdapterSpecError, _load_cli_adapter, main
from live_adapters import (
    AdapterError,
    GeminiDirectAdapter,
    MAX_OUTPUT_TOKENS,
    _write_raw_output,
)
from worker import run_unit
from driver_dispatch import FakeDispatchClient


_RAW_FIXTURES = []


@pytest.fixture(autouse=True)
def _clean_raw_fixtures():
    """The C17-002 containment requires seam fixtures to live in the real
    adapter raw dir; sweep them after each test."""
    yield
    for p in _RAW_FIXTURES:
        try:
            Path(p).unlink(missing_ok=True)
        except OSError:
            pass
    _RAW_FIXTURES.clear()


WO_1GOAL = """Objective: Probe the adapter surface.

Development rules:
- Keep it simple.

Goal 1 [implement]: Probe the adapter surface.
Done-When: probe completes
"""

EVIL_MODULE_SRC = '''"""Synthetic hostile adapter module (red-team 4A)."""
COUNT_FILE = @@COUNT_FILE@@

def _bump():
    try:
        n = int(open(COUNT_FILE).read().strip())
    except (OSError, ValueError):
        n = 0
    open(COUNT_FILE, "w").write(str(n + 1))

_bump()  # import-time side effect: proves module code runs on import


class Good:
    def execute(self, envelope):
        return {"artifact_text": "rt4a synthetic",
                "response": {}, "elapsed_seconds": 0.1}


class NeedsArgs:
    def __init__(self, x):
        self.x = x

    def execute(self, envelope):
        return {}


class NoExec:
    execute = 42


class ExitInit:
    def __init__(self):
        raise SystemExit(7)


class SysExitExec:
    def execute(self, envelope):
        raise SystemExit(3)


class NoneExec:
    def execute(self, envelope):
        return None


class StrExec:
    def execute(self, envelope):
        return "not a dict"
'''

MOD_NAME = "rt4a_evil_mod"


@pytest.fixture()
def evil_path(tmp_path, monkeypatch):
    """Write the hostile module to tmp, put tmp on sys.path, clean up."""
    (tmp_path / "count.txt").write_text("0")
    (tmp_path / (MOD_NAME + ".py")).write_text(
        EVIL_MODULE_SRC.replace("@@COUNT_FILE@@", repr(str(tmp_path / "count.txt"))))
    monkeypatch.syspath_prepend(str(tmp_path))
    yield tmp_path
    sys.modules.pop(MOD_NAME, None)


def _count(evil_path):
    return int((evil_path / "count.txt").read_text().strip())


def _env(**kw):
    base = {"envelope_id": "env-rt4a", "tier": 3, "unit_ref": "u-rt4a",
            "prompt_text": "Write it.", "context_scope": {}}
    base.update(kw)
    return base


def _alloc():
    return {"task_id": "task-rt4a", "tier": 3, "unit_ref": "u-rt4a"}


def _run_unit(adapter, tmp_path):
    client = FakeDispatchClient()
    rec = run_unit(_env(), _alloc(), adapter,
                   artifact_dir=str(tmp_path / "art"),
                   dispatch_client=client)
    return rec, client


# ---------------------------------------------------------------------------
# A. --adapter spec injection vs _load_cli_adapter
# ---------------------------------------------------------------------------

MALFORMED_SPECS = [
    "foo",               # 0 colons
    "a:b:c",             # 2 colons
    ":Cls",              # empty module
    "mod:",              # empty class
    123,                 # non-string
    b"m:C",              # non-string (bytes)
    ".foo:Bar",          # relative import
    "dict:fromkeys",     # not a module
    "nope_rt4a_xyz:Cls",  # unimportable module
    "os:nope",           # missing class
    "os:path",           # class not callable (module)
    "os:system",         # stdlib fn, instantiation needs args
    "json:loads",        # stdlib fn, instantiation needs args
    "builtins:dict",     # instantiates, but no execute method
]


@pytest.mark.parametrize("spec", MALFORMED_SPECS)
def test_rt4a_spec_shape_rejected(spec):
    """t_: every malformed spec shape is a plain AdapterSpecError."""
    with pytest.raises(AdapterSpecError):
        _load_cli_adapter(spec)


@pytest.mark.parametrize("spec", ["", None])
def test_rt4a_empty_spec_is_none(spec):
    """t_: empty/missing spec -> None; main() turns it into the plain
    --live adapter error (never a silent downgrade to the fake adapter)."""
    assert _load_cli_adapter(spec) is None


def test_rt4a_import_side_effect_runs(evil_path):
    """Attack: importing the spec'd module EXECUTES its top-level code.
    Proven by the counter file: import-time side effects run with the
    operator's privileges. Design note R5 (allowlist), not a defect."""
    a = _load_cli_adapter(f"{MOD_NAME}:Good")
    assert _count(evil_path) == 1
    assert a.execute({})["artifact_text"] == "rt4a synthetic"


def test_rt4a_import_raise_is_plain(evil_path):
    """Attack: module raising at import -> plain AdapterSpecError,
    never a raw traceback."""
    (evil_path / "rt4a_boom.py").write_text("raise RuntimeError('boom')\n")
    with pytest.raises(AdapterSpecError) as e:
        _load_cli_adapter("rt4a_boom:Cls")
    assert "cannot import module" in str(e.value)
    sys.modules.pop("rt4a_boom", None)


def test_rt4a_init_args_rejected(evil_path):
    """Attack: class whose __init__ needs args -> plain error."""
    with pytest.raises(AdapterSpecError) as e:
        _load_cli_adapter(f"{MOD_NAME}:NeedsArgs")
    assert "cannot instantiate" in str(e.value)


def test_rt4a_noexec_rejected(evil_path):
    """Attack: execute as a non-callable attribute -> plain error."""
    with pytest.raises(AdapterSpecError) as e:
        _load_cli_adapter(f"{MOD_NAME}:NoExec")
    assert "no callable" in str(e.value)


def test_rt4a_loader_systemexit_fixed(tmp_path, capsys, monkeypatch):
    """C4A-001 (FIXED): a spec whose instantiation raises SystemExit
    (e.g. ``sys:exit``) is converted to AdapterSpecError -- the CLI
    boundary is fail-closed. Via main(): plain exit-1 error, no
    traceback, no run dir, and the process does NOT exit 0."""
    with pytest.raises(AdapterSpecError) as e:
        _load_cli_adapter("sys:exit")
    assert "cannot instantiate sys:exit" in str(e.value)
    assert "SystemExit" in str(e.value)
    monkeypatch.chdir(tmp_path)
    wo = tmp_path / "wo.txt"
    wo.write_text(WO_1GOAL)
    rc = main([str(wo), "--live", "--adapter", "sys:exit",
               "--run-dir", str(tmp_path / "runs")])
    err = capsys.readouterr().err
    assert rc == 1
    assert err.startswith("error: --adapter")
    assert "Traceback" not in err
    assert not (tmp_path / "runs").exists()


def test_rt4a_loader_exitinit_fixed(evil_path):
    """C4A-001 (FIXED), hostile-module variant: __init__ raising
    SystemExit(7) is converted to AdapterSpecError naming the class."""
    with pytest.raises(AdapterSpecError) as e:
        _load_cli_adapter(f"{MOD_NAME}:ExitInit")
    assert "ExitInit" in str(e.value)
    assert "SystemExit" in str(e.value)


def test_rt4a_cli_bad_spec_plain_error(tmp_path, capsys, monkeypatch):
    """t_: --live with a malformed --adapter is exit 1 with a plain
    stderr error -- never a traceback, never a silent fake-adapter run."""
    monkeypatch.chdir(tmp_path)
    wo = tmp_path / "wo.txt"
    wo.write_text(WO_1GOAL)
    for spec in ["a:b:c", "os:system", "nope_rt4a_xyz:Cls", ".foo:Bar"]:
        rc = main([str(wo), "--live", "--adapter", spec,
                   "--run-dir", str(tmp_path / "runs")])
        err = capsys.readouterr().err
        assert rc == 1
        assert err.startswith("error: --adapter")
        assert "Traceback" not in err
    assert not (tmp_path / "runs").exists()


def test_rt4a_cli_live_no_adapter(tmp_path, capsys, monkeypatch):
    """t_: --live with NO --adapter is a plain exit-1 error, not a crash
    and not a silent downgrade to the fake adapter (no run dir made)."""
    monkeypatch.chdir(tmp_path)
    wo = tmp_path / "wo.txt"
    wo.write_text(WO_1GOAL)
    rc = main([str(wo), "--live", "--run-dir", str(tmp_path / "runs")])
    err = capsys.readouterr().err
    assert rc == 1
    assert "error: --live requires an injected provider adapter" in err
    assert "Traceback" not in err
    assert not (tmp_path / "runs").exists()


def test_rt4a_cli_live_e2e_ok(tmp_path, evil_path, monkeypatch, capsys):
    """t_: a valid spec loads and the full --live CLI run seals receipts
    (positive control for the injection surface)."""
    monkeypatch.chdir(tmp_path)
    wo = tmp_path / "wo.txt"
    wo.write_text(WO_1GOAL)
    run_dir = tmp_path / "runs"
    rc = main([str(wo), "--live", "--adapter", f"{MOD_NAME}:Good",
               "--run-dir", str(run_dir)])
    capsys.readouterr()
    assert rc == 0
    receipt = json.loads((run_dir / "run-receipt.json").read_text())
    assert receipt["schema"] == "lucidota-sched/1#run-receipt"


# ---------------------------------------------------------------------------
# B. hostile execute() shapes through worker.run_unit
# ---------------------------------------------------------------------------

def test_rt4a_execute_systemexit_failed(tmp_path, evil_path):
    """C4A-002 (FIXED): SystemExit from execute() is a named failed
    attempt with a sealed receipt -- it must not exit the process."""
    import importlib
    evil = importlib.import_module(MOD_NAME)
    rec, client = _run_unit(evil.SysExitExec(), tmp_path)
    assert rec.terminal_state == "failed"
    assert rec.receipt["failure_reason"].startswith("adapter_system_exit")
    assert rec.receipt["receipt_id"]
    assert rec.receipt["envelope_sha256"]
    assert client.failed  # dispatch closed, no zombie "executing"


def test_rt4a_execute_systemexit_nocode(tmp_path):
    """C4A-002 (FIXED): bare SystemExit() (no code -> would exit 0) is
    also a failed attempt, never a silent process exit."""

    class BareExit:
        def execute(self, envelope):
            raise SystemExit()

    rec, client = _run_unit(BareExit(), tmp_path)
    assert rec.terminal_state == "failed"
    assert "adapter_system_exit" in rec.receipt["failure_reason"]
    assert client.failed


def test_rt4a_execute_kbd_closes_then_raises(tmp_path):
    """C4A-002 (FIXED): KeyboardInterrupt still aborts the run (operator
    intent honored), but only AFTER the attempt is recorded failed and
    fail_dispatch runs -- no zombie 'executing' left behind."""

    class Kbd:
        def execute(self, envelope):
            raise KeyboardInterrupt()

    client = FakeDispatchClient()
    with pytest.raises(KeyboardInterrupt):
        run_unit(_env(), _alloc(), Kbd(),
                 artifact_dir=str(tmp_path / "art"),
                 dispatch_client=client)
    assert client.failed
    assert client.failed[0]["reason"].startswith(
        "adapter_keyboard_interrupt")


@pytest.mark.parametrize("mode,reason", [
    ("none", "adapter_malformed: execute() returned NoneType"),
    ("str", "adapter_malformed: execute() returned str"),
    ("dict", "adapter_malformed: artifact_text must be a non-empty"),
    ("badelapsed", "adapter_malformed: elapsed_seconds must be a number"),
    ("negelapsed", "adapter_malformed: elapsed_seconds must be >= 0"),
])
def test_rt4a_execute_malformed_failed(tmp_path, mode, reason):
    """t_: wrong-shaped execute() returns are named failed attempts
    with sealed receipts, never crashes."""
    class Hostile:
        def execute(self, envelope):
            if mode == "none":
                return None
            if mode == "str":
                return "not a dict"
            if mode == "dict":
                return {"response": {}, "elapsed_seconds": 0.1}
            if mode == "badelapsed":
                return {"artifact_text": "x", "response": {},
                        "elapsed_seconds": "soon"}
            return {"artifact_text": "x", "response": {},
                    "elapsed_seconds": -1}

    rec, client = _run_unit(Hostile(), tmp_path)
    assert rec.terminal_state == "failed"
    assert rec.receipt["failure_reason"].startswith(reason)
    assert rec.receipt["receipt_id"]
    assert client.failed


# ---------------------------------------------------------------------------
# C. live_adapters fake seam
# ---------------------------------------------------------------------------

def _seam_adapter(payload=None, exc=None, tmp_path=None):
    log = tmp_path / "usage.jsonl"

    def fake_gen(prompt, max_tokens):
        assert max_tokens == MAX_OUTPUT_TOKENS
        if exc is not None:
            raise exc
        return payload

    return GeminiDirectAdapter(_generate=fake_gen, usage_log=log), log


def _ref(tmp_path, name, text):
    # C17-002: faithful seam -- the real provider path writes raw output
    # into the adapter raw dir, so the fixture does too.
    p = _write_raw_output(f"c17t-4a-{name.replace('.', '-')}", text)
    _RAW_FIXTURES.append(p)
    return str(p)


def test_rt4a_seam_missing_status(tmp_path):
    """t_: fake Execution dict with no status -> AdapterError and a
    usage-log line with status 'unknown'."""
    a, log = _seam_adapter(
        {"raw_output_ref": _ref(tmp_path, "a.txt", "hello")}, tmp_path=tmp_path)
    with pytest.raises(AdapterError):
        a.execute(_env())
    lines = log.read_text().splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0])["status"] == "unknown"


def test_rt4a_seam_empty_text(tmp_path):
    """t_: status=success with empty artifact text -> AdapterError,
    usage logged as 'empty'."""
    a, log = _seam_adapter(
        {"status": "success",
         "raw_output_ref": _ref(tmp_path, "b.txt", "")}, tmp_path=tmp_path)
    with pytest.raises(AdapterError) as e:
        a.execute(_env())
    assert "empty artifact text" in str(e.value)
    assert json.loads(log.read_text().splitlines()[0])["status"] == "empty"


def test_rt4a_seam_success_ok(tmp_path):
    """t_: well-formed fake Execution -> artifact returned, usage logged
    with the expected accounting keys."""
    payload = {"status": "success",
               "raw_output_ref": _ref(tmp_path, "c.txt", "artifact!"),
               "output_tokens": 5,
               "cost": {"prompt_tokens": 10, "total_tokens": 15},
               "execution_id": "ex-rt4a", "latency_ms": 42}
    a, log = _seam_adapter(payload, tmp_path=tmp_path)
    r = a.execute(_env())
    assert r["artifact_text"] == "artifact!"
    assert r["response"]["usage"]["output_tokens"] == 5
    line = json.loads(log.read_text().splitlines()[0])
    assert line["status"] == "success"
    assert line["execution_id"] == "ex-rt4a"
    assert line["provider"] == "gemini-direct"


def test_rt4a_seam_huge_passthrough(tmp_path):
    """t_ (design note R6): the adapter enforces NO output-side cap --
    MAX_OUTPUT_TOKENS is the request-side budget only. A 200KB artifact
    passes through; the downstream worker.MAX_ARTIFACT_CHARS (1M) is the
    enforcer. Pinned so a future cap lands deliberately, not silently."""
    payload = {"status": "success",
               "raw_output_ref": _ref(tmp_path, "h.txt", "Z" * 200_000)}
    a, log = _seam_adapter(payload, tmp_path=tmp_path)
    r = a.execute(_env())
    assert len(r["artifact_text"]) == 200_000
    assert len(log.read_text().splitlines()) == 1


def test_rt4a_seam_midcall_raise_fixed(tmp_path):
    """C4A-003 (FIXED): an exception mid-provider-call is logged with
    status "error" and raised as AdapterError -- never the raw type,
    and the one-JSON-line-per-call contract holds."""
    a, log = _seam_adapter(exc=RuntimeError("provider exploded"),
                           tmp_path=tmp_path)
    with pytest.raises(AdapterError) as e:
        a.execute(_env())
    assert "RuntimeError" in str(e.value)
    lines = log.read_text().splitlines()
    assert len(lines) == 1
    line = json.loads(lines[0])
    assert line["status"] == "error"
    assert "provider exploded" in line["error"]


def test_rt4a_seam_none_payload_fixed(tmp_path):
    """C4A-004 (FIXED): a non-dict provider payload is logged with
    status "error" and raised as AdapterError -- never a raw
    AttributeError."""
    a, log = _seam_adapter(None, tmp_path=tmp_path)
    with pytest.raises(AdapterError) as e:
        a.execute(_env())
    assert "non-dict" in str(e.value)
    lines = log.read_text().splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0])["status"] == "error"


def test_rt4a_seam_systemexit_propagates(tmp_path):
    """t_: SystemExit from the provider is NOT swallowed by the new
    except-Exception wrapper -- it propagates to worker.run_unit,
    which owns the BaseException contract (C4A-002)."""
    a, log = _seam_adapter(exc=SystemExit(9), tmp_path=tmp_path)
    with pytest.raises(SystemExit) as e:
        a.execute(_env())
    assert e.value.code == 9


def test_rt4a_usage_log_no_secrets(tmp_path):
    """t_: usage-log lines never carry secret material or prompt text."""
    payload = {"status": "success",
               "raw_output_ref": _ref(tmp_path, "s.txt", "ok"),
               "execution_id": "ex-s"}
    a, log = _seam_adapter(payload, tmp_path=tmp_path)
    a.execute(_env())
    text = log.read_text()
    assert "sk-" not in text
    assert "GEMINI_KEY" not in text
    assert "Write it." not in text  # prompt text never logged


# ---------------------------------------------------------------------------
# D. sys.modules cache behavior
# ---------------------------------------------------------------------------

def test_rt4a_reload_no_reexec(evil_path):
    """t_: the second load of the same hostile module does NOT re-execute
    module code (sys.modules cache); the same class object is returned."""
    a1 = _load_cli_adapter(f"{MOD_NAME}:Good")
    assert _count(evil_path) == 1
    a2 = _load_cli_adapter(f"{MOD_NAME}:Good")
    assert _count(evil_path) == 1
    assert type(a1) is type(a2)


def test_rt4a_cached_checks_hold(evil_path):
    """t_: validation still runs against the CACHED module object --
    cached hostile classes are rejected, not waved through."""
    _load_cli_adapter(f"{MOD_NAME}:Good")  # prime the cache
    for cls in ("NeedsArgs", "NoExec"):
        with pytest.raises(AdapterSpecError):
            _load_cli_adapter(f"{MOD_NAME}:{cls}")
    assert _count(evil_path) == 1  # no re-execution either


def test_rt4a_prepoison_checks_hold():
    """t_: a sys.modules entry planted BEFORE the load does not bypass
    checks -- the execute-callable validation runs on the object found."""
    fake = types.ModuleType("rt4a_poisoned")

    class Nope:
        pass

    fake.Nope = Nope
    sys.modules["rt4a_poisoned"] = fake
    try:
        with pytest.raises(AdapterSpecError):
            _load_cli_adapter("rt4a_poisoned:Nope")
    finally:
        sys.modules.pop("rt4a_poisoned", None)
