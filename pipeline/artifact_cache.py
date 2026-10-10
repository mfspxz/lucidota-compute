"""Content-addressed artifact cache for deterministic units.

Adoption sprint 2026-10-10 (cf. Bazel action cache / Nix /usr/store):
a deterministic unit is a pure function of its inputs, so identical
inputs must not re-execute. Key = sha256 over the canonical
(goal text, artifact relpath, code-ref tree digest): a pipeline change
invalidates the cache by construction.

The cache is ADVISORY: the driver still seals whatever bytes it uses and
records cache_hit in the receipt. Corrupt entries are treated as misses
(never served). Eviction is manual (delete the cache dir).

Location: $PIPELINE_ARTIFACT_CACHE, else ~/.cache/lucidota-pipeline/artifacts
(outside any git repo by design). All writes are atomic (temp + rename).
Deterministic, stdlib only.
"""

import hashlib
import json
import os
import tempfile
from pathlib import Path
from typing import Any, Dict, Optional

CACHE_VERSION = "1"


def cache_dir() -> Path:
    override = os.environ.get("PIPELINE_ARTIFACT_CACHE")
    if override:
        return Path(override)
    return Path.home() / ".cache" / "lucidota-pipeline" / "artifacts"


def cache_key(goal_text: str, artifact_relpath: str,
              code_ref_digest: str) -> str:
    """Content-addressed key for a deterministic unit's inputs."""
    canonical = json.dumps({
        "v": CACHE_VERSION,
        "goal": goal_text,
        "artifact": artifact_relpath,
        "code_ref": code_ref_digest,
    }, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _paths(key: str, base: Optional[Path] = None):
    d = base or cache_dir()
    return d / (key + ".artifact"), d / (key + ".json")


def lookup(key: str, base: Optional[Path] = None) -> Optional[bytes]:
    """Return cached artifact bytes on hit, None on miss or corruption."""
    art_path, meta_path = _paths(key, base)
    try:
        meta = json.loads(meta_path.read_bytes())
        blob = art_path.read_bytes()
    except (OSError, ValueError):
        return None
    if meta.get("v") != CACHE_VERSION or meta.get("key") != key:
        return None
    digest = hashlib.sha256(blob).hexdigest()
    if digest != meta.get("artifact_sha256"):
        return None  # corrupt entry: never serve, treat as miss
    return blob


def store(key: str, artifact: bytes, meta_extra: Optional[Dict[str, Any]] = None,
          base: Optional[Path] = None) -> Path:
    """Atomically store artifact bytes under key. Returns the artifact path."""
    art_path, meta_path = _paths(key, base)
    art_path.parent.mkdir(parents=True, exist_ok=True)
    meta = {
        "v": CACHE_VERSION,
        "key": key,
        "artifact_sha256": hashlib.sha256(artifact).hexdigest(),
        "bytes": len(artifact),
    }
    if meta_extra:
        meta.update(meta_extra)
    # temp + rename: readers never see a partial write
    fd, tmp = tempfile.mkstemp(dir=str(art_path.parent), prefix=".tmp-artifact-")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(artifact)
        os.replace(tmp, art_path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    fd, tmp = tempfile.mkstemp(dir=str(meta_path.parent), prefix=".tmp-meta-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(meta, f, sort_keys=True)
        os.replace(tmp, meta_path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    return art_path


def invalidate(key: str, base: Optional[Path] = None) -> bool:
    """Remove one entry. Returns True if something was removed."""
    art_path, meta_path = _paths(key, base)
    removed = False
    for p in (art_path, meta_path):
        try:
            p.unlink()
            removed = True
        except OSError:
            pass
    return removed
