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

import hashlib
from pathlib import Path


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
