# DEPRECATED (2026-10-10, rust-audit converter B): ported to Rust at
# ~/workspace/rust-audit/rs-compute/src/bin/prompts-rs.rs — 7 Rust unit tests
# green, 47 differential cases byte-identical vs this module.
# ARCHIVED, not deleted: this file still runs unchanged. Do not modify;
# fix the Rust port instead. See ~/workspace/rust-audit/RUST-AUDIT.md.
"""PIPE-001 -- Prompts registry: distribute, never author (lucidota-sched/1).

The registry maps ``(prompt_id, version)`` -> immutable prompt text, addressed
by sha256. The scheduler DISTRIBUTES pinned ``(prompt_id, version, sha256)``
tuples to tier envelopes; it never authors, rewrites, judges, or selects
prompt text. This module carries no model-call imports (static check in
``prompts_test.py``) -- there is no code path here that can generate,
paraphrase, or score prompt content.

Structural rules enforced here:
- Prompts are developer-defined/supplied. Registration requires the caller
  to supply the text AND its sha256; a mismatch is rejected (fail-closed).
- Immutable once registered: re-registering the same id+version with
  different text raises. Re-registering identical text is an idempotent no-op.
- ``pin(prompt_id)`` resolves the highest registered version (numeric
  version ordering, so "10" > "9", not lexical).
- One clearly-marked DEFAULT placeholder prompt (``default-tier-rules`` v1)
  is seeded on import so the pipeline has a pinned prompt before any
  developer-supplied prompts exist. PRODUCTION PROMPTS ARE DEVELOPER-SUPPLIED
  REPLACEMENTS: register your own prompt ids/versions and pin those instead;
  the default exists only so envelope construction is total, never to be
  treated as production guidance.
- On-disk content-addressed copies live in
  ``~/workspace/compute/pipeline-prompts/`` (``<prompt_id>/<version>.txt``
  plus ``INDEX.json``). ``verify_disk_index()`` audits that directory against
  this registry's pins.

Spec: ~/workspace/batch-compile/SPEC/12-implementation-backlog.md PIPE-001.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path

# ---------------------------------------------------------------------------
# Canonical identity
# ---------------------------------------------------------------------------

PROMPTS_VERSION = "prompts/1"

DEFAULT_PROMPT_ID = "default-tier-rules"
DEFAULT_PROMPT_VERSION = "1"

#: Upper bound on prompt text size. Deterministic, fail-closed: oversized
#: text is rejected, never truncated.
MAX_PROMPT_CHARS = 65536

_RE_PROMPT_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
_RE_VERSION = re.compile(r"^\d+(?:\.\d+)*$")
_RE_SHA256 = re.compile(r"^[0-9a-f]{64}$")

_I64_MIN = -(2 ** 63)
_I64_MAX = 2 ** 63 - 1


def _check_i64(name: str, value: int) -> int:
    """XIMPL-2 guard: integer fields are signed 64-bit only."""
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"{name} must be an i64 integer, got {type(value).__name__}")
    if not (_I64_MIN <= value <= _I64_MAX):
        raise ValueError(f"{name}={value} outside i64 range (XIMPL-2 guard)")
    return value


# ---------------------------------------------------------------------------
# DEFAULT placeholder prompt
# ---------------------------------------------------------------------------

#: PLACEHOLDER -- NOT production guidance. The four development rules are
#: verbatim from the SPEC/12-implementation-backlog.md §13 example work order
#: (also the demo_e2e_test.py fixture). Developers MUST register their own
#: prompt ids/versions for production and pin those; this entry exists so the
#: registry is never empty and envelope construction is total.
DEFAULT_PROMPT_TEXT = """\
DEFAULT PLACEHOLDER PROMPT -- default-tier-rules v1 (prompts/1)

This placeholder ships with the prompts registry so tier envelopes always
have a pinned prompt. Production prompts are developer-supplied: register
your own (prompt_id, version, text, sha256) and pin those instead. The
registry distributes pinned prompts; it never authors them.

Development rules:
- Preserve existing work.
- Reuse the existing stack.
- Keep deterministic logic deterministic.
- Do not exceed assigned resource limits.
"""


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _version_key(version: str) -> tuple[int, ...]:
    return tuple(int(p) for p in version.split("."))


# ---------------------------------------------------------------------------
# Records
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Prompt:
    """One registered prompt. Immutable once created."""

    prompt_id: str
    version: str
    text: str
    sha256: str

    def pin_tuple(self) -> tuple[str, str, str]:
        """The distributed pin: (prompt_id, version, sha256)."""
        return (self.prompt_id, self.version, self.sha256)


# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------

class PromptRegistry:
    """Developer-populated registry of versioned, immutable prompts.

    The scheduler reads this registry and distributes pins; it never
    authors prompt text.
    """

    def __init__(self) -> None:
        self._prompts: dict[tuple[str, str], Prompt] = {}

    def register(self, prompt_id: str, version: str, text: str,
                 sha256: str) -> Prompt:
        """Register a prompt. Fail-closed on every contract violation.

        - empty/malformed prompt_id, version, or sha256 -> rejected
        - supplied sha256 != sha256(text) -> rejected
        - same id+version with different text -> rejected (immutability)
        - same id+version with identical text -> idempotent no-op (returns
          the existing Prompt)
        """
        if not isinstance(prompt_id, str) or not _RE_PROMPT_ID.match(prompt_id):
            raise ValueError(f"malformed prompt_id {prompt_id!r}")
        if not isinstance(version, str) or not _RE_VERSION.match(version):
            raise ValueError(f"malformed version {version!r}")
        if not isinstance(sha256, str) or not _RE_SHA256.match(sha256):
            raise ValueError(f"malformed sha256 {sha256!r}")
        if not isinstance(text, str) or not text:
            raise ValueError("prompt text must be a non-empty string")
        _check_i64("text_chars", len(text))
        if len(text) > MAX_PROMPT_CHARS:
            raise ValueError(
                f"prompt text exceeds {MAX_PROMPT_CHARS} chars (rejected, not truncated)")
        actual = _sha256_text(text)
        if actual != sha256:
            raise ValueError(
                f"sha256 mismatch for {prompt_id}@{version}: supplied "
                f"{sha256[:12]}... != sha256(text) {actual[:12]}... (fail-closed)")
        key = (prompt_id, version)
        existing = self._prompts.get(key)
        if existing is not None:
            if existing.sha256 != sha256:
                raise ValueError(
                    f"immutable prompt {prompt_id}@{version}: re-register with "
                    f"different text rejected (existing sha256 {existing.sha256[:12]}..., "
                    f"attempted {sha256[:12]}...)")
            return existing  # idempotent: byte-identical re-register
        prompt = Prompt(prompt_id=prompt_id, version=version, text=text,
                        sha256=sha256)
        self._prompts[key] = prompt
        return prompt

    def get(self, prompt_id: str, version: str) -> str:
        """Return the registered text. Unknown id+version -> plain error."""
        try:
            return self._prompts[(prompt_id, version)].text
        except KeyError:
            raise KeyError(
                f"unknown prompt {prompt_id!r}@{version!r}: register it first"
            ) from None

    def get_prompt(self, prompt_id: str, version: str) -> Prompt:
        """Return the full Prompt record. Unknown id+version -> plain error."""
        try:
            return self._prompts[(prompt_id, version)]
        except KeyError:
            raise KeyError(
                f"unknown prompt {prompt_id!r}@{version!r}: register it first"
            ) from None

    def pin(self, prompt_id: str) -> tuple[str, str]:
        """Resolve the latest registered version -> (version, sha256).

        Version ordering is numeric per dotted component. Unknown prompt_id
        -> plain error, never a guess.
        """
        versions = [v for (pid, v) in self._prompts if pid == prompt_id]
        if not versions:
            raise KeyError(
                f"unknown prompt {prompt_id!r}: register it first")
        latest = max(versions, key=_version_key)
        return (latest, self._prompts[(prompt_id, latest)].sha256)

    def prompt_ids(self) -> list[str]:
        """Registered prompt ids, sorted (deterministic order)."""
        return sorted({pid for (pid, _) in self._prompts})

    def versions(self, prompt_id: str) -> list[str]:
        """Registered versions for a prompt id, numeric order (deterministic)."""
        return sorted(
            (v for (pid, v) in self._prompts if pid == prompt_id),
            key=_version_key)

    def verify_disk_index(self, index_path: str | Path) -> list[str]:
        """Audit a pipeline-prompts INDEX.json against this registry.

        Returns a list of plain error strings (empty = clean). Every entry
        in the index must resolve to a registered prompt whose sha256 matches
        the file bytes on disk.
        """
        errors: list[str] = []
        try:
            index = json.loads(Path(index_path).read_text(encoding="utf-8"))
        except Exception as exc:
            return [f"disk index unreadable: {type(exc).__name__}: {exc}"]
        if not isinstance(index, dict):
            return ["disk index is not a mapping"]
        if index.get("prompts_version") != PROMPTS_VERSION:
            errors.append(
                f"disk index prompts_version {index.get('prompts_version')!r} "
                f"!= {PROMPTS_VERSION!r}")
        entries = index.get("entries")
        if not isinstance(entries, dict):
            return errors + ["disk index 'entries' is not a mapping"]
        base = Path(index_path).resolve().parent
        for prompt_id, versions in entries.items():
            if not isinstance(versions, dict):
                errors.append(f"index entry {prompt_id!r}: versions not a mapping")
                continue
            for version, meta in versions.items():
                if not isinstance(meta, dict):
                    errors.append(
                        f"index entry {prompt_id!r}@{version!r}: meta not a mapping")
                    continue
                rel = meta.get("path")
                want_sha = meta.get("sha256")
                if not isinstance(rel, str) or not rel:
                    errors.append(
                        f"index entry {prompt_id!r}@{version!r}: missing path")
                    continue
                target = (base / rel).resolve()
                try:
                    # Path-prefix string comparison is bypassable
                    # ("prompts-evil" startswith "prompts"); is_relative_to
                    # is the correct containment check.
                    if not target.is_relative_to(base):
                        errors.append(
                            f"index entry {prompt_id!r}@{version!r}: "
                            f"path escapes index dir")
                        continue
                    data = target.read_bytes()
                except OSError as exc:
                    errors.append(
                        f"index entry {prompt_id!r}@{version!r}: "
                        f"unreadable ({exc})")
                    continue
                disk_sha = hashlib.sha256(data).hexdigest()
                if want_sha != disk_sha:
                    errors.append(
                        f"index entry {prompt_id!r}@{version!r}: index sha256 "
                        f"!= sha256(file bytes)")
                    continue
                try:
                    reg = self.get_prompt(prompt_id, version)
                except KeyError:
                    errors.append(
                        f"index entry {prompt_id!r}@{version!r}: not registered")
                    continue
                if reg.sha256 != disk_sha:
                    errors.append(
                        f"index entry {prompt_id!r}@{version!r}: registry sha256 "
                        f"!= sha256(file bytes)")
        return errors


# ---------------------------------------------------------------------------
# Module-level default registry (seeded on import)
# ---------------------------------------------------------------------------

_DEFAULT_REGISTRY = PromptRegistry()
_DEFAULT_REGISTRY.register(
    DEFAULT_PROMPT_ID,
    DEFAULT_PROMPT_VERSION,
    DEFAULT_PROMPT_TEXT,
    _sha256_text(DEFAULT_PROMPT_TEXT),
)


def register(prompt_id: str, version: str, text: str, sha256: str) -> Prompt:
    """Register a prompt on the process-default registry."""
    return _DEFAULT_REGISTRY.register(prompt_id, version, text, sha256)


def get(prompt_id: str, version: str) -> str:
    """Look up prompt text on the process-default registry."""
    return _DEFAULT_REGISTRY.get(prompt_id, version)


def get_prompt(prompt_id: str, version: str) -> Prompt:
    """Look up the full Prompt record on the process-default registry."""
    return _DEFAULT_REGISTRY.get_prompt(prompt_id, version)


def pin(prompt_id: str) -> tuple[str, str]:
    """Pin the latest version of a prompt: (version, sha256)."""
    return _DEFAULT_REGISTRY.pin(prompt_id)


def prompt_ids() -> list[str]:
    """All registered prompt ids, sorted."""
    return _DEFAULT_REGISTRY.prompt_ids()


def versions(prompt_id: str) -> list[str]:
    """Registered versions for a prompt id, numeric order."""
    return _DEFAULT_REGISTRY.versions(prompt_id)


def verify_disk_index(index_path: str | Path) -> list[str]:
    """Audit a pipeline-prompts INDEX.json against the default registry."""
    return _DEFAULT_REGISTRY.verify_disk_index(index_path)
