"""pipeline package init — import-time code-identity snapshot.

This init runs before ANY pipeline submodule loads: every
``from pipeline import X`` / ``import pipeline.X`` executes it first.
The snapshot below is therefore the earliest moment the package can
observe the measured tree, regardless of entry point.

MEDIUM wave18 2026-10-10 (batch15-cycle43): the snapshot used to live
on driver.py's first lines, which closed the import-vs-seal TOCTOU
only for driver-first entry points. Any process importing a measured
module before pipeline.driver (``from pipeline import checks`` first)
reopened the identical swap-restore bypass deterministically -- the
snapshot attested PRISTINE bytes while tampered code operated
(false-clean). Taking it here closes the class for every package
import path.

This init must stay stdlib-only apart from .code_snapshot (which is
itself stdlib-only): importing a measured module here would defeat
the snapshot.
"""

from .code_snapshot import (
    _audit_live_modules,
    _code_ref_files,
    _diff_code_ref_digests,
    _digest_sha256,
    _module_state_digest,
    _snapshot_import_time_digests,
    _truncate_drift,
)

# Import-time snapshot: taken on the FIRST lines of the package init,
# BEFORE any measured submodule can load (see module docstring).
# Compared against seal-time bytes in driver._pipeline_code_ref.
# Only meaningful when the sealed run used this same tree (pdir
# match); otherwise the import-time fields seal as None (honest
# unknown, not false-clean). Residual: entry points that bypass the
# package entirely (bare ``import checks`` with pipeline/ itself on
# sys.path, e.g. pytest run from inside pipeline/) never execute this
# init -- driver.py takes a fallback snapshot on its own first lines
# for that path, before its own measured imports.
_IMPORT_TIME_DIGESTS: dict = _snapshot_import_time_digests()

__all__ = [
    "_IMPORT_TIME_DIGESTS",
    "_audit_live_modules",
    "_code_ref_files",
    "_diff_code_ref_digests",
    "_digest_sha256",
    "_module_state_digest",
    "_snapshot_import_time_digests",
    "_truncate_drift",
]
