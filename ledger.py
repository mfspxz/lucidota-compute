"""
Universal append-only execution ledger.

This is the canonical execution stream for ALL compute sources.
Provider-specific logs (e.g. ~/workspace/nvidia-usage/calls.jsonl) are
legacy views; this ledger is the universal one the router learns from.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from contracts import Execution

import integrity

LEDGER_PATH = Path(__file__).resolve().parent / "executions.jsonl"


def record(execution: Execution) -> dict:
    """
    Append an Execution to the universal ledger with hash-chain integrity
    (RT-C1). Signature unchanged: takes Execution, returns the record dict
    as written (now including _seq / _prev_hash / _record_hash).
    Legacy unchained records already in the file become the genesis anchor.
    """
    rec = execution.to_dict()
    return integrity.append_chained(LEDGER_PATH, rec)


def count() -> int:
    if not LEDGER_PATH.exists():
        return 0
    with open(LEDGER_PATH) as f:
        return sum(1 for _ in f)


def ingest_legacy_nvidia(calls_path: str | None = None,
                         limit: int | None = None) -> int:
    """
    Backfill: convert the legacy nvidia-usage/calls.jsonl stream into
    universal Execution records. One-way; legacy file untouched.
    """
    p = Path(calls_path or "/home/hatch/workspace/nvidia-usage/calls.jsonl")
    if not p.exists():
        return 0
    n = 0
    with open(p) as f:
        for line in f:
            if limit is not None and n >= limit:
                break
            line = line.strip()
            if not line:
                continue
            try:
                c = json.loads(line)
            except Exception:
                continue
            status = {"ok": "success", "error": "error"}.get(
                c.get("status"), c.get("status", "unknown"))
            ex = Execution(
                execution_id=c.get("call_id", ""),
                source_id="nvidia-nim-hosted",
                request_hash="",
                configuration={"model": c.get("model"),
                               "max_tokens_requested": c.get("max_tokens_requested")},
                status=status,
                output_tokens=c.get("completion_tokens"),
                latency_ms=c.get("latency_ms"),
                cost={"prompt_tokens": c.get("prompt_tokens"),
                      "total_tokens": c.get("total_tokens"),
                      "purpose": c.get("purpose"),
                      "task_class": c.get("task_class")},
                error={"message": c.get("error")} if c.get("error") else None,
                created_at=c.get("timestamp", ""),
            )
            record(ex)
            n += 1
    return n


if __name__ == "__main__":
    import sys as _s
    if "--ingest-nvidia" in _s.argv:
        print("ingested:", ingest_legacy_nvidia())
    else:
        print("universal executions:", count())
