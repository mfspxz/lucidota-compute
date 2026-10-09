# QUOTA-SEEDS.md — PIPE-004 allocator quota seeds

**Status:** lane-time seed documentation. Values are labeled per 03-schemas.md §0.8
(`[M]` measured, `[D]` declared/unmeasured). Declared values are never promoted
to measured.

## Seeded pools

| Pool | `rpm_ceiling` | `limit_provenance` | Source |
|---|---|---|---|
| NVIDIA (`nvidia-nim-hosted`) | 39 | `policy` | `nvidia_rpm.py::DEFAULT_RPM` — the **operator pacing directive** (token-bucket hard ceiling). The provider's true rate limit is UNVERIFIED: zero 429/402 responses have ever been observed. Schedule sustainably BELOW 39. |
| Gemini (`gemini-direct`) | 10 | `measured` | Adapter probe 2026-10-08: 5 rapid calls @2s spacing → 4×200 then 503. Brochure nominal 15 RPM was disproven on the wire. |

Pool IDs are deterministic: `"pool-" + sha256("<name>-rpm")[:12]`.

## Explicitly NOT seeded

- **TPM in/out, concurrency — `UNMEASURED` (UF-007).** Symbolic sentinel only.
  `reserve()` gates on the `rate-1m` pool; any request needing TPM or
  concurrency gating is refused with `NO_MEASURED_EVIDENCE`. The scheduler's λ
  equation can only be filled on the RPM and latency terms today.
- **ai-router lane caps — `DECLARED_ONLY` (UF-009).** Per-lane `rpmLimit` values
  on `/health` are declared, never measured; the adapter protocol forbids
  promoting them. Not seeded as capacity.
- **DeepSeek / Mistral / OpenRouter — UNKNOWN.** No adapter or probe data exists.
- **NVIDIA budget "5000 calls" — UNVERIFIED estimate.** Never used as a hard
  ceiling; the burn guard pauses the lane at 0.55 utilization instead.

## Reservation mechanics

- Atomic under a single `threading.Lock`: `held + units <= limit` is checked and
  applied in one critical section — 32 concurrent reservers cannot double-spend.
- TTL 120s (cf. Exchange 60s lease precedent: bounded, atomic winner).
- States: `reserved → consumed | released | expired` (terminal; no resurrection).
- Every mutation AND every refusal is appended to
  `~/workspace/compute/pipeline/pipeline-reservations.jsonl`
  (lane write-scope note: the batch brief names `~/workspace/compute/pipeline-reservations.jsonl`,
  but this lane's permitted write scope is `pipeline/` only, so the log lives at
  `pipeline/pipeline-reservations.jsonl`; the driver may relocate it later).
- `QuotaCoordinator.replay_log()` rebuilds pool accounting from the log after a
  crash — restarts never reset the effective budget.

## Default provider plan (deterministic, operator-overridable)

| Tier | Provider | Model | Pool |
|---|---|---|---|
| 3 (single checks, max parallelism) | nvidia | nvidia-nim | NVIDIA rpm pool |
| 2 (check groups) | nvidia | nvidia-nim | NVIDIA rpm pool |
| 1 (full-context developer) | gemini | gemini-direct | Gemini rpm pool |

Override via `assign_tiered(..., provider_plan={tier: {provider, model, pool_id}})`.

## govern_fn contract (stub at lane time)

`govern_fn(proposal) -> {"allowed": bool, "governor_receipt_ref": str, "reason_code": str|None}`

- `allowed=True` requires a non-empty `governor_receipt_ref` — every allocation
  cites it (acceptance criterion).
- `allowed=False` requires a `governor.py` `REASON_CODES` member; no allocation
  is emitted (a Refusal is recorded).
- `govern_fn` raising → treated as denial, reason `UNAVAILABLE` (fail-closed:
  no governor, no allocation).
- Production wiring (later lane): build `governor.TaskFeatures` from the
  proposal, call `governor.govern(task, proposer="pipeline-allocator")`, map
  `{"decision","receipt","governance"}` to this shape.

## Schema notes (coded to brief; defects recorded in lane receipt)

1. The batch brief's T2/T1 assignment profiles use `completion`; the canonical
   contract (03 §21) requires `completion_condition` — coded to §21.
2. The brief's T1 profile lists `specs_refs: [], constraints`; §21 requires
   `specs_ref: string` + `constraints_ref: string` + `full_checklist` — coded to §21.
3. The allocation record (brief's join of assignment-envelope + quota-reservation)
   has no dedicated schema id; it carries exactly the brief's fields plus one
   additive `assignment` field (the envelope, needed by `schedule_order`;
   additive fields permitted within schema v1 per 03 §0.1).
