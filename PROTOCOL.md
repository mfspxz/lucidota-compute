# Universal Compute Source Protocol

Prime directive: **treat every source of computation as unknown until characterized.**
NVIDIA is the first specimen under the microscope, not the architecture.

## The pipeline

```
DISCOVER → IDENTIFY → DECLARE → PROBE → CHARACTERIZE → EVALUATE
→ VERIFY → PROFILE → REGISTER → ROUTE → OBSERVE → RECALIBRATE
```

A source becomes routable for specific capability classes when it has
enough evidence — not when it passes every probe.

## Core distinctions (never collapse)

- DECLARED ≠ MEASURED — provider metadata is a claim; probes are behavior.
- MEASURED ≠ VERIFIED — a probe result is not an outcome.
- CAPABILITY ≠ TASK SUCCESS — can-do is not did-do.
- TASK SUCCESS ≠ ROUTING OPTIMALITY — regret is the real metric.
- CHEAP ≠ EFFICIENT — a cheap source failing 70% costs more than an expensive one succeeding.
- SELF-REPORT ≠ EVIDENCE — "I succeeded" is what the source said, not proof.
- UNKNOWN ≠ FAILURE; FAILURE ≠ INCAPABILITY.
- Ternary everywhere: PROVEN / DISPROVEN / UNKNOWN (+ NOT_TESTED operationally).

## Routing question

Not "which model should I call" but:

> What computation does this task require, and which available source has
> the best verified probability of accomplishing it under current constraints?

Objective: maximize expected verified utility =
  P(verified success) × value − compute − latency − verification
  − failure/retry − risk penalty.
Hard constraints filter first (capability, security, authority, budget,
deadline); then optimize among feasible candidates. The router may return
NO_FEASIBLE_SOURCE or INSUFFICIENT_EVIDENCE.

## Evidence hierarchy (evaluators)

1. Ground-truth state → 2. deterministic oracle → 3. formal validator
4. test suite → 5. independent computation → 6. cross-check
7. structured evaluator → 8. reference comparison → 9. independent judge
10. self-report (weakest — a claim, not proof).

## Raw data is sacred

Preserve source declaration, request, input, config, raw output, timings,
resource measurements, errors, evaluation results, verification receipts,
environment, hashes. Rescoring historical executions must never require
re-spending scarce compute.

## Authority

Capability ≠ authority. Track can_compute / can_read / can_write /
can_execute / can_network / can_modify / can_delete / can_publish /
can_access_secret separately. Fail closed.

## Implementation order (boring first)

1. Universal contracts (this repo: contracts.py) — DONE
2. Source registry (registry.py) — DONE
3. Adapter system (adapters/) — NVIDIA first — DONE
4. Probe engine — the NVIDIA probe scripts are the first instance
5. Evaluator engine — quality/ is the first instance
6. Capability profiles — quality/capability-profile schema
7. Deterministic router — hard constraints → measured capability → expected success
8. Production observations — routing-observations.jsonl
9. Calibration — predicted vs actual
10. Learned routing — only after trustworthy data exists

The first router is explicit rules over measured data. A transparent router
with excellent evidence beats a neural router trained on garbage labels.

## Layout

```
~/workspace/compute/
  PROTOCOL.md            this file
  contracts.py           ComputeSource, Capability, Execution, Receipt, ...
  registry.py            source registry + hard-constraint filtering
  ledger.py              universal append-only execution ledger
  adapters/
    nvidia.py            first adapter (wraps ~/workspace/nvidia-usage/)
  executions.jsonl       canonical execution stream (all sources)
  registry.json          registered sources
```

`~/workspace/nvidia-usage/calls.jsonl` is the legacy provider-specific
stream. New executions go to the universal ledger; the NVIDIA adapter can
backfill history on demand.

## NVIDIA Credit Policy — burn, don't hoard

NVIDIA credits are an intentionally allocated production resource, not a
treasure to conserve. An economically rational router that minimizes
immediate cost will hoard them; a strategically rational router spends them.

1. Unused credits have no value. 1,843 unused of 2,000 is hoarding, not optimization.
2. Never spend on trivial work merely to consume quota. Value bar: 0.30.
3. Prefer NVIDIA for difficult, large-context, high-value, high-information work.
4. Prefer NVIDIA for independent second opinions (`cross_check` strategy) when
   verification value is high. Independent cognition, not just compute.
5. Prefer NVIDIA for capability characterization (`characterizes_source`):
   only the source being measured can fill its own evidence gaps.
6. When underutilized, actively identify valuable work:
   `budget.suggest_quota_work()` — unmeasured capability cells first.
7. Never let free sources silently absorb high-value work merely because they
   are cheaper. Presumption: task value >= 0.60 and NVIDIA feasible -> NVIDIA,
   rebuttable ONLY by measured quality evidence for the cheaper source.
   Nominal EU ("no failure data") is not evidence and never rebuts.
8. Every NVIDIA execution produces: production artifact, execution telemetry,
   evaluation, verification, capability evidence.
9. Expiry is UNKNOWN — no published date, so no panic curve. The utilization
   term is gentle. Do not manufacture urgency.
10. Symmetric guard: the spend presumption lifts at >= 80% utilization.
    Conservation becomes rational again when the quota is nearly gone.

Objectives the router distinguishes (they are NOT the same):
  minimize immediate compute cost / maximize useful production /
  maximize scarce-resource utilization / maximize information gained /
  maximize expected verified outcome.

## Delegation is first-class

Neither Muse nor NVIDIA is "the boss" — the router/governor is. Strategies:
  single | cascade (cheap first, escalate) | war_room (Ultra, full evidence) |
  cross_check (independent solve both sides, verifier compares).
OperatorDispatch: the router routes work to the operator itself as one
compute source among others. CrossCheck: the pattern above.
