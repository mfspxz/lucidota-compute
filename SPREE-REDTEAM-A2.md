# SPREE RED TEAM — Agent 2 (Compute Falsification Gate & Lane Claiming)

**Date:** 2026-10-09 ~02:00 PDT
**Target:** ~/workspace/compute/
**Method:** Live adversarial testing (not code review). All findings reproduced with running code.

---

## FINDING 1: Receipt Forgery via Unverified Ledger Hashes [HIGH]

**Claim:** The court's receipt binding (`court._pl_receipt_index`) prevents fabricated evidence from yielding ESTABLISHED.

**Attack:** Appended a forged record to a test ledger with a fabricated `(claim_id, evidence_hash)` pair. The `prev_hash` chain was consistent, but the `hash` field was invented (never computed from content).

**Result:** `chain accepted: True`, `forged receipt resolves: True`, `forged entry binds: True`.

**Root cause:** `_pl_receipt_index` verifies `prev_hash` linkage but NEVER recomputes the record `hash` from content. It trusts the stored hash field.

**Impact:** A write-capable attacker can forge arbitrary receipts without breaking the chain. This is a concrete instance of RT-SWEEP-2026-10-08-001 (unkeyed chains), specific to the court's binding logic.

**Status:** PROVEN (reproduced). Not in falsification.jsonl as a distinct court-binding finding.

---

## FINDING 2: Queue Double-Claim via Unlocked Read-Modify-Write [HIGH]

**Claim:** Lane claiming is safe from double-claims.

**Attack:** 4 concurrent processes draining the same queue. Each loaded the pending list, then marked tasks as dispatched.

**Result:** All 4 processes "claimed" the same 20 tasks (`claims: [20, 20, 20, 20]`). In a mixed test (2 marking dispatched, 2 marking failed), the final state showed only one writer's marks — the other writer's updates vanished entirely (lost update).

**Root cause:** `queue._save()` rewrites the entire file with no inter-process lock. `queue.mark()` is read-modify-write without atomicity.

**Impact:** In production with multiple drain workers, tasks get double/triple/quadruple-claimed, and status updates are silently lost.

**Status:** PROVEN (reproduced with multi-process test).

---

## FINDING 3: Dispatch Double-Completion TOCTOU [MEDIUM]

**Claim:** A dispatch can only be completed once (`complete_dispatch` raises RuntimeError if already completed).

**Attack:** Two processes completing the same dispatch simultaneously with different 50MB artifacts (widening the hash-compute window).

**Result:** Both completions succeeded. `completed events: 2` with different artifact hashes.

**Root cause:** The status check (`st["status"] in ("completed",)`) and the append are not atomic. The file hashing window allows both to pass the check before either appends.

**Impact:** A dispatch can have two "completions" with different artifacts. The folded state shows last-writer-wins, silently discarding the first completion's artifact hash.

**Status:** PROVEN (reproduced).

---

## FINDING 4: NVIDIA 39 RPM Bypass via AI-Router Lane [LOW]

**Claim:** "39 requests/minute is a HARD MAXIMUM... the scheduler physically cannot issue call #40 inside a rolling minute."

**Attack:** Code inspection of all NVIDIA call paths.

**Result:** The `nvidia_rpm.acquire()` bucket is ONLY enforced in `adapters/nvidia.py` (direct CLI calls). The ai-router's nvidia lane (`adapters/ai_router.py`) does NOT call `acquire()` — it relies on the worker's own per-lane limits.

**Impact:** The "hard maximum" claim is only true for direct NVIDIA calls. Traffic via the ai-router's nvidia lane bypasses the local bucket entirely.

**Status:** PROVEN (code inspection). Severity LOW because the worker enforces its own limits, but the documentation claim is overstated.

---

## FINDING 5: Parallelization Factor Not Instrumented [INFO]

**Claim:** AGENTS.md defines "Parallelization Factor = (sum of lane test counts) / (wall-clock minutes). Target: +20% per wave."

**Attack:** Searched codebase for the computation.

**Result:** The metric is NOT computed anywhere in code. No instrumentation, no tracking, no verification.

**Impact:** Any reported Parallelization Factor values are hand-computed and unverifiable. The "+20% per wave" target cannot be audited.

**Status:** PROVEN (absence verified). Not a vulnerability, but a measurement gap.

---

## NEGATIVE CONTROLS (held)

- **Fabricated all-True evidence** → UNKNOWN (not ESTABLISHED). The court's negative control works.
- **Benchmark reproducibility:** `bench_router.py` re-ran with identical verdicts. Ties reported as ties (honest).
- **Single-process double-complete:** Blocked correctly (the TOCTOU requires true concurrency).

---

## Summary

| # | Finding | Severity | Status |
|---|---------|----------|--------|
| 1 | Receipt forgery via unverified hashes | HIGH | PROVEN |
| 2 | Queue double-claim / lost updates | HIGH | PROVEN |
| 3 | Dispatch double-completion TOCTOU | MEDIUM | PROVEN |
| 4 | NVIDIA RPM bypass via ai-router | LOW | PROVEN |
| 5 | Parallelization Factor not instrumented | INFO | PROVEN |

**Recommendations:**
1. `court._pl_receipt_index`: recompute record hashes from content (or document the trust assumption explicitly).
2. `queue._save`/`mark`: add fcntl locking around read-modify-write (same pattern as `integrity._locked`).
3. `dispatch.complete_dispatch`: hold the lock across check-and-append, or use an atomic compare-and-swap on the event log.
4. Document the NVIDIA RPM scope accurately (direct vs ai-router paths).
5. Instrument the Parallelization Factor or remove the target.

---
*Red team: Agent 2. No commits made. All tests used temp directories; production files untouched.*
