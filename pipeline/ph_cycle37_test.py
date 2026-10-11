"""ph_cycle37_test.py — import-snapshot placement (wave18 MEDIUM, batch15).

History: the batch-11 import-time digest snapshot sat ~1300 lines AFTER
the measured-import block in driver.py (wave16: swap-restore defeated
it 4/5 while the receipt sealed pristine hashes with empty drift), so
batch13 moved it to driver.py's first lines. Wave18 showed THAT
placement was entry-point-dependent: any process importing a measured
module before pipeline.driver (``from pipeline import checks`` first)
reopened the identical bypass deterministically with a false-clean
attestation. Batch15-cycle43 moved the snapshot to
pipeline/__init__.py: every ``from pipeline import X`` executes the
package init before the submodule loads, so the snapshot precedes ALL
measured imports regardless of entry point. These tests pin the new
placement structurally (source order) and functionally.
"""
import hashlib
from pathlib import Path

import pytest

import driver
from driver import (
    _diff_code_ref_digests,
    _snapshot_import_time_digests,
)

PIPELINE_DIR = Path(driver.__file__).resolve().parent

_MEASURED = ("allocate", "checks", "partition", "workorder",
             "driver_dispatch", "driver_guards", "flags", "worker")


def test_package_init_snapshots_before_any_measured_import():
    """PROPERTY: snapshot precedes all measured imports; source-order invariant

pipeline/__init__.py must take the snapshot before importing
    anything measured -- in fact it must import NOTHING measured at
    all (only stdlib + .code_snapshot) before the snapshot line."""
    lines = (PIPELINE_DIR / "__init__.py").read_text().splitlines()
    snap_idx = next(
        i for i, l in enumerate(lines)
        if l.startswith("_IMPORT_TIME_DIGESTS")
    )
    for i, l in enumerate(lines[:snap_idx]):
        s = l.strip()
        if s.startswith(("import ", "from ")):
            assert not any(m in s for m in _MEASURED), (
                f"__init__.py line {i+1} imports a measured module "
                f"before the snapshot: {s!r}"
            )


def test_snapshot_machinery_is_stdlib_only():
    """PROPERTY: snapshot machinery imports nothing measured

code_snapshot.py (imported on __init__'s first lines) must not
    import any measured module -- otherwise the snapshot itself would
    load tamperable code before observing the tree."""
    lines = (PIPELINE_DIR / "code_snapshot.py").read_text().splitlines()
    for i, l in enumerate(lines):
        s = l.strip()
        if s.startswith(("import ", "from ")):
            assert not any(m in s for m in _MEASURED), (
                f"code_snapshot.py line {i+1} imports a measured module: {s!r}"
            )


def test_driver_reexports_snapshot_before_measured_imports():
    """PROPERTY: re-export precedes measured imports

driver.py's first import block must pull the snapshot from the
    package (executing __init__.py) before the measured-import block."""
    lines = (PIPELINE_DIR / "driver.py").read_text().splitlines()
    # The snapshot re-export block: `from pipeline import (` ... with
    # _IMPORT_TIME_DIGESTS in its names, on driver's first lines.
    snap_idx = next(
        i for i, l in enumerate(lines)
        if l.strip() == "from pipeline import ("
    )
    snap_names = "\n".join(lines[snap_idx:snap_idx + 8])
    assert "_IMPORT_TIME_DIGESTS" in snap_names, (
        "driver.py must re-export _IMPORT_TIME_DIGESTS from the package"
    )
    import_idx = next(
        i for i, l in enumerate(lines)
        if "from pipeline import allocate" in l or l.strip() == "import allocate"
    )
    assert snap_idx < import_idx, (
        f"snapshot re-export at line {snap_idx+1} must precede measured "
        f"imports at line {import_idx+1}"
    )


def test_snapshot_covers_current_tree_bytes():
    """PROPERTY: snapshot digests match live bytes

On a clean tree the import-time snapshot digests match the live
    file bytes (no drift between import and now)."""
    pdir = Path(driver.__file__).resolve().parent
    snap = _snapshot_import_time_digests(pdir)
    assert snap["pdir"] == str(pdir.resolve())
    assert snap["digests"], "snapshot must not be empty"
    for rel, f in driver._code_ref_files(pdir):
        expect = hashlib.sha256(f.read_bytes()).hexdigest()
        assert snap["digests"][rel] == expect, f"stale digest for {rel}"


def test_diff_detects_post_import_tamper(tmp_path):
    """PROPERTY: diff detects post-import tamper

Simulated swap-restore: snapshot, tamper a measured file, diff
    must itemize it (the wave-16 attack shape at unit level)."""
    pdir = Path(driver.__file__).resolve().parent
    before = _snapshot_import_time_digests(pdir)["digests"]
    # Tamper in-memory only: diff seal-digests with one changed entry
    seal = dict(before)
    victim = next(iter(seal))
    seal[victim] = "0" * 64
    drift = _diff_code_ref_digests(seal, before)
    assert drift == [f"changed:{victim}"]
    assert _diff_code_ref_digests(before, before) == []


def test_module_snapshot_is_populated():
    """CHANGE-DETECTION: pins module snapshot populated

The module-level snapshot taken at driver import is populated
    (not an empty dict from a failed early call)."""
    snap = driver._IMPORT_TIME_DIGESTS
    assert snap and snap["digests"]
    assert snap["pdir"] == str(Path(driver.__file__).resolve().parent.resolve())
