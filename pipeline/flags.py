# DEPRECATED (2026-10-10, rust-audit converter B): ported to Rust at
# ~/workspace/rust-audit/rs-compute/src/bin/flags-rs.rs — 5 Rust unit tests
# green, 18 differential cases byte-identical vs this module.
# ARCHIVED, not deleted: this file still runs unchanged. Do not modify;
# fix the Rust port instead. See ~/workspace/rust-audit/RUST-AUDIT.md.
"""PIPE-006 -- pipeline feature flags.

Exact contract: SPEC/11-migration.md section 3.

    PIPELINE_MODE=off      # default; burn.py ignores the pipeline entirely
    PIPELINE_MODE=shadow   # allocator plans; burn.py executes as today
    PIPELINE_MODE=enforced # burn.py runs run_pipeline_cycle()
    PIPELINE_KILL=1        # overrides any mode to off-semantics immediately

Env vars are read at CALL TIME, never cached, so a kill takes effect on the
next cycle. Flag state is recorded in every cycle receipt (mode value +
source). No provider calls; no IO beyond os.environ.
"""

from __future__ import annotations

import os

OFF = "off"
SHADOW = "shadow"
ENFORCED = "enforced"

_KILL_VALUES = frozenset({"1", "true", "yes"})


def mode() -> str:
    """Current pipeline mode from PIPELINE_MODE. Unknown values -> "off"."""
    v = os.environ.get("PIPELINE_MODE", "").strip().lower()
    return v if v in (OFF, SHADOW, ENFORCED) else OFF


def killed() -> bool:
    """True when PIPELINE_KILL overrides any mode to off-semantics."""
    return os.environ.get("PIPELINE_KILL", "").strip().lower() in _KILL_VALUES


def enabled() -> bool:
    """True only when the pipeline loop may run: enforced and not killed."""
    return mode() == ENFORCED and not killed()
