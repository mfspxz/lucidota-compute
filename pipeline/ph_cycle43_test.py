"""ph_cycle43_test.py — snapshot entry-point independence (wave18 MEDIUM).

The batch-13 snapshot (driver.py's first lines) closed the wave-16
swap-restore bypass ONLY for driver-first entry points. Wave18 proved
any process importing a measured module before pipeline.driver
(``from pipeline import checks`` first) reopened the identical bypass
deterministically: the snapshot attested PRISTINE bytes while tampered
code operated (false-clean). Batch15-cycle43 moved the snapshot to
pipeline/__init__.py -- every package import path executes the init
before the submodule loads. These tests pin the entry-point
independence functionally, in fresh subprocesses (the attack order
cannot be reproduced in-process: the test process already imported
the package).
"""
import subprocess
import sys
from pathlib import Path

import pytest

import driver

PIPELINE_DIR = Path(driver.__file__).resolve().parent


def _run(code: str) -> "subprocess.CompletedProcess[str]":
    return subprocess.run(
        [sys.executable, "-c", code],
        cwd=PIPELINE_DIR.parent, capture_output=True, text=True, timeout=60,
    )


def test_checks_first_driver_uses_package_init_snapshot():
    """PROPERTY: entry-point independence; checks-first order

The wave-18 attack order: import a measured module BEFORE
    pipeline.driver. The snapshot driver sees must be IDENTICAL to the
    one taken at package init, before checks loaded -- not a later
    driver-local snapshot."""
    code = (
        "from pipeline import checks;",
        "import pipeline.driver as d;",
        "import pipeline;",
        "assert d._IMPORT_TIME_DIGESTS is pipeline._IMPORT_TIME_DIGESTS, "
        "'driver snapshot is not the package-init snapshot';",
        "assert d._IMPORT_TIME_DIGESTS['digests'], 'snapshot empty';",
        "print('SNAPSHOT-IDENTITY-OK')",
    )
    r = _run("".join(code))
    assert r.returncode == 0, r.stderr[-2000:]
    assert "SNAPSHOT-IDENTITY-OK" in r.stdout


def test_snapshot_taken_with_no_measured_imports():
    """PROPERTY: init-only snapshot precedes all measured imports

``import pipeline`` alone (no measured submodule) must already
    populate the snapshot -- proving it precedes ALL measured imports
    on every package entry path."""
    code = (
        "import pipeline, sys;",
        "assert pipeline._IMPORT_TIME_DIGESTS['digests'], 'snapshot empty';",
        "assert 'pipeline.checks' not in sys.modules, 'checks loaded?!';",
        "assert 'pipeline.driver' not in sys.modules, 'driver loaded?!';",
        "print('INIT-ONLY-SNAPSHOT-OK')",
    )
    r = _run("".join(code))
    assert r.returncode == 0, r.stderr[-2000:]
    assert "INIT-ONLY-SNAPSHOT-OK" in r.stdout


def test_driver_first_same_snapshot_object():
    """PROPERTY: one snapshot per process regardless of entry order

Driver-first entry must see the same snapshot object too: one
    snapshot per process, taken at package init, regardless of order."""
    code = (
        "import pipeline.driver as d;",
        "from pipeline import checks;",
        "import pipeline;",
        "assert d._IMPORT_TIME_DIGESTS is pipeline._IMPORT_TIME_DIGESTS;",
        "print('DRIVER-FIRST-IDENTITY-OK')",
    )
    r = _run("".join(code))
    assert r.returncode == 0, r.stderr[-2000:]
    assert "DRIVER-FIRST-IDENTITY-OK" in r.stdout
