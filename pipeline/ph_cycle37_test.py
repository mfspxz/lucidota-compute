"""ph_cycle37_test.py — import-snapshot placement (wave16 MEDIUM, batch13).

The batch-11 import-time digest snapshot sat ~1300 lines AFTER the
measured-import block in driver.py, so a swap-restore around the
victim's import defeated it 4/5 end-to-end while the receipt sealed
pristine hashes with empty drift. The snapshot must run on the FIRST
lines of driver.py, before any measured import. These tests pin the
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


def _driver_source_lines():
    return Path(driver.__file__).read_text().splitlines()


def test_snapshot_assignment_precedes_measured_imports():
    """The module-level _IMPORT_TIME_DIGESTS assignment must come before
    the first measured import (the try: block importing allocate/checks/
    partition/workorder/driver_dispatch/driver_guards/flags)."""
    lines = _driver_source_lines()
    snap_idx = next(
        i for i, l in enumerate(lines)
        if l.startswith("_IMPORT_TIME_DIGESTS: dict = _snapshot_import_time_digests()")
    )
    import_idx = next(
        i for i, l in enumerate(lines)
        if "from pipeline import allocate" in l or l.strip() == "import allocate"
    )
    assert snap_idx < import_idx, (
        f"snapshot at line {snap_idx+1} must precede measured imports at line {import_idx+1}"
    )


def test_snapshot_helpers_defined_before_measured_imports():
    """_code_ref_files/_snapshot_import_time_digests/_diff_code_ref_digests
    must be defined before the measured-import block (they are stdlib-only
    and the snapshot call needs them)."""
    lines = _driver_source_lines()
    import_idx = next(
        i for i, l in enumerate(lines)
        if "from pipeline import allocate" in l or l.strip() == "import allocate"
    )
    for name in (
        "def _code_ref_files(",
        "def _snapshot_import_time_digests(",
        "def _diff_code_ref_digests(",
    ):
        def_idx = next(i for i, l in enumerate(lines) if l.startswith(name))
        assert def_idx < import_idx, f"{name} at line {def_idx+1} must precede imports"


def test_snapshot_covers_current_tree_bytes():
    """On a clean tree the import-time snapshot digests match the live
    file bytes (no drift between import and now)."""
    pdir = Path(driver.__file__).resolve().parent
    snap = _snapshot_import_time_digests(pdir)
    assert snap["pdir"] == str(pdir.resolve())
    assert snap["digests"], "snapshot must not be empty"
    for rel, f in driver._code_ref_files(pdir):
        expect = hashlib.sha256(f.read_bytes()).hexdigest()
        assert snap["digests"][rel] == expect, f"stale digest for {rel}"


def test_diff_detects_post_import_tamper(tmp_path):
    """Simulated swap-restore: snapshot, tamper a measured file, diff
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
    """The module-level snapshot taken at driver import is populated
    (not an empty dict from a failed early call)."""
    snap = driver._IMPORT_TIME_DIGESTS
    assert snap and snap["digests"]
    assert snap["pdir"] == str(Path(driver.__file__).resolve().parent.resolve())
