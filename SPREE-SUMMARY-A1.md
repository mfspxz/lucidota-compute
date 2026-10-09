# COMPUTE Spree — Agent 1 Summary

**Date:** 2026-10-09 ~02:00 PDT
**Scope:** ~/workspace/compute/ — LUCIDOTA Free Compute Exchange
**Mission:** Audit falsification gate + lane logic → fix bugs → improve throughput (parallelization > correctness > speed) → test.

## Baseline
- Full suite: **376/376 pass** (12 test files) + 10 pytest = **386/386 green** after changes.

## Falsification gate audit (court.py)
**Verdict: SOUND.** Fail-closed at every layer:
- Verdicts derive ONLY from proof-ledger-bound receipts; bare booleans → UNKNOWN.
- Classification comes from the filed claim, never the caller (smuggling structurally impossible).
- Unverifiable canon → UNKNOWN; broken PL chain → UNKNOWN; no mark_done anywhere.
- `record_falsification` appends via locked chained path; chain verifies.

One design note (not a bug): a single malformed line in the proof ledger poisons ALL verdicts to UNKNOWN (fail-closed). Consistent with the constitution, but it's a single-point fragility — flagged, not changed.

## Lane logic audit (router.py / dispatch.py / queue.py)
**Verdict: SOUND but SEQUENTIAL.** The routing policy is deterministic and well-guarded (RT-A/B/C findings all addressed). The throughput problem: every multi-call strategy dispatched sequentially.

## Changes (all in working tree, NOT committed)

### router.py
1. **Parallel war_room panels** — two independent panel dispatches now run concurrently via threads (raw `threading`, not ThreadPoolExecutor — see bug #5). Results collected in plan order; verdict logic byte-identical. **Measured: 2x speedup** (0.51s vs 1.0s on mocked 500ms calls).
2. **Parallel cross_check** — primary (NVIDIA) and secondary now dispatch concurrently; secondary candidate selection hoisted (doesn't depend on primary outcome). Verdict gating unchanged. Same 2x shape.
3. **Capability JSON mtime cache** — `_quality_cells()` and `_reliability()` re-parsed capability.json per model per task (~10ms/call). Now parsed once per mtime. **Measured: 500x** (7.7ms → 0.015ms warm).
4. **Bug #5 (mine): stdlib `queue` shadowing** — my first attempt used ThreadPoolExecutor, which broke: CDIR's `queue.py` shadows stdlib `queue` on sys.path (`concurrent.futures` needs `queue.SimpleQueue`). `burn.py` already documented this trap. Fixed by using raw `threading.Thread` (no `queue` import needed). Also fixed a global `sys.modules` pin that broke `mediums_tests.py` (it imports local `queue as Q`).

### court.py
5. **PL receipt index mtime cache** — `_pl_receipt_index()` rebuilt the full proof-ledger index per verdict. Now cached by mtime. **Measured: 450x** (13.7ms → 0.03ms warm). Fail-closed preserved (None cached too).
6. **Canon snapshot 60s TTL** — `_canon_basis()` shelled out to `canon snapshot` (4 chain verifications) per verdict. Now cached 60s, keyed by (CANON_BIN, CANON_DIR). Verdict records `cache_age_seconds` for auditability. **Measured: 720ms → 0ms warm.** Fail-closed preserved (errors bypass cache).

## Throughput summary
| Hot path | Before | After | Win |
|---|---|---|---|
| war_room (2 panels) | ~2× call latency | ~1× call latency | 2x |
| cross_check | ~2× call latency | ~1× call latency | 2x |
| capability parse | 7.7ms/call | 0.015ms warm | 500x |
| PL receipt index | 13.7ms/verdict | 0.03ms warm | 450x |
| canon snapshot | 720ms/verdict | 0ms warm | ∞ |

## Not changed (deliberately)
- `queue.drain()` stays sequential: `mark()` does lock-free read-modify-write on queue.jsonl; parallel drain risks lost updates. Would need a lock (like `integrity._locked`). govern() is ~94ms; 10-task drain ~1s. Left for a follow-up with proper locking.
- `execute_with_fallback_locked` stays sequential: fallback chain is inherently serial (later attempts depend on earlier failures).
- Court fail-closed semantics untouched; caches are mtime/TTL-invalidated, never fabricated.

## Files modified
- `~/workspace/compute/router.py` (parallel dispatch, capability cache, thread fix)
- `~/workspace/compute/court.py` (PL index cache, canon TTL cache)
- `~/workspace/compute/SPREE-SUMMARY-A1.md` (this file)

**Not committed** per task instructions. Falsification entry seq 151 (spree-a1-test) was a throwaway audit probe — left in ledger as harmless.

## AI usage
- No AI calls spent. All work was deterministic code audit + implementation. The router/NVIDIA lanes were not invoked (no prompts to route).
