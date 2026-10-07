"""
Consistent input-file policy (RT-C14).

Before this module, corrupt-input handling was arbitrary per loader:
corrupt capability.json crashed route(); corrupt registry.json crashed
route(); corrupt queue.jsonl lines were silently dropped. Fail-closed and
fail-dead were mixed with no policy.

THE POLICY
----------
Every input file falls into exactly one of three states:

1. CORRUPT (unparseable content)
   -> raise CorruptInput. ALWAYS. Never swallowed, never defaulted.
   Fail LOUD. The corruption is never silent; the *caller* decides whether
   that means fail-closed (no routing) or fail-dead (crash), but the loader
   itself never hides it.

2. MISSING (absent file)
   -> degrade gracefully: return the empty value ([], {}, None) PLUS a
   recorded InputWarning(kind="missing"). Missing is not corruption;
   downstream logic (e.g. NO_FEASIBLE_SOURCE on an empty registry) already
   handles emptiness correctly.

3. PARTIAL (JSONL with some bad lines)
   -> skip the bad lines, COUNT them, warn per line (capped). The good
   records are still usable; the loss is visible, never silent.

Every canonical loader returns (data, warnings). Backward-compatible thin
wrappers (registry.load, queue._load) keep their old signatures and stash
the latest warnings on the module as `last_warnings`.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


class InputError(Exception):
    """Base for all input-file problems. Always carries the path."""

    def __init__(self, path: str | Path, message: str):
        self.path = str(path)
        super().__init__(f"{self.path}: {message}")


class CorruptInput(InputError):
    """Content exists but is unparseable.

    Raised — never returned, never swallowed. A corrupt trust file must not
    silently become an empty trust file (that would be fail-open: routing
    on fabricated emptiness). Fail loud; let the caller close the gate.
    """

    def __init__(self, path: str | Path, message: str,
                 line: int | None = None, col: int | None = None):
        self.line = line
        self.col = col
        loc = ""
        if line is not None:
            loc = f"line {line}" + (f", col {col}" if col else "") + ": "
        super().__init__(path, f"CORRUPT input — {loc}{message}")


@dataclass
class InputWarning:
    """A non-fatal input problem. Recorded, counted, visible."""
    kind: str          # "missing" | "corrupt_line" | "corrupt_lines_summary"
    path: str
    line: int | None   # 1-based line number, or None for file-level
    message: str
    count: int = 0     # corrupt_lines_summary: total bad lines skipped


def load_json(path: str | Path) -> tuple[Any, list[InputWarning]]:
    """Load a JSON document.

    MISSING -> (None, [missing warning]).
    CORRUPT (undecodable bytes, unreadable, bad JSON) -> raise CorruptInput.
    """
    p = Path(path)
    if not p.exists():
        return None, [InputWarning("missing", str(p), None,
                                   "file absent; degraded gracefully")]
    try:
        raw = p.read_text(encoding="utf-8")
    except UnicodeDecodeError as e:
        raise CorruptInput(p, f"undecodable bytes: {e}")
    except OSError as e:
        raise CorruptInput(p, f"unreadable: {e}")
    try:
        return json.loads(raw), []
    except json.JSONDecodeError as e:
        raise CorruptInput(p, e.msg, line=e.lineno, col=e.colno)


def load_jsonl(path: str | Path,
               max_line_warnings: int = 10) -> tuple[list[Any], list[InputWarning]]:
    """Load a JSONL log.

    MISSING -> ([], [missing warning]).
    Bad LINES -> skipped, counted, warned (per-line warnings capped;
    a summary warning carries the total).
    File-level corruption (undecodable bytes, unreadable) -> raise
    CorruptInput. A file we cannot decode at all is not "some bad lines".
    """
    p = Path(path)
    if not p.exists():
        return [], [InputWarning("missing", str(p), None,
                                 "file absent; degraded gracefully")]
    try:
        text = p.read_text(encoding="utf-8")
    except UnicodeDecodeError as e:
        raise CorruptInput(p, f"undecodable bytes: {e}")
    except OSError as e:
        raise CorruptInput(p, f"unreadable: {e}")
    records: list[Any] = []
    warnings: list[InputWarning] = []
    dropped = 0
    for lineno, line in enumerate(text.splitlines(), start=1):
        s = line.strip()
        if not s:
            continue
        try:
            records.append(json.loads(s))
        except json.JSONDecodeError as e:
            dropped += 1
            if len([w for w in warnings if w.kind == "corrupt_line"]) < max_line_warnings:
                warnings.append(InputWarning(
                    "corrupt_line", str(p), lineno,
                    f"skipped bad line: {e.msg}"))
    if dropped:
        warnings.append(InputWarning(
            "corrupt_lines_summary", str(p), None,
            f"{dropped} bad line(s) skipped total",
            count=dropped))
    return records, warnings


def dropped_count(warnings: list[InputWarning]) -> int:
    """Total dropped-line count carried by a warnings list."""
    total = sum(w.count for w in warnings
                if w.kind == "corrupt_lines_summary")
    if total:
        return total
    return sum(1 for w in warnings if w.kind == "corrupt_line")
