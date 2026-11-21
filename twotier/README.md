# twotier — two-tier routing + escalation ladder

Rust policy module for the compute router, from Karpathy lensA:
- "How I use LLMs" #2 — **escalation ladder**: try the fast non-thinking
  model first, escalate to the reasoning model only on suspicion of
  inadequacy.
- "Deep Dive into LLMs" #10 — **80/90 tier routing**: fast lane default,
  thinking lane for multi-step reasoning / adversarial verification /
  novel problem classes.

## What it does

1. **Tier routing** (`route_tier`): pure function of the task profile.
   Thinking lane on declared triggers — adversarial verification >
   novel problem class > multi-step reasoning (or task_class
   `"reasoning"`). Everything else takes the fast lane (default).
2. **Failure-triggered escalation** (`decide_escalation`): after a fast-lane
   attempt, escalate exactly on: execution error, confidence below
   threshold, or verifier rejection. A clean pass never escalates.
   Bounded: one guaranteed second chance (`max_escalations`, default 1).
3. **Escalated brief** (`escalated_brief`): re-run brief with the failure
   attached as evidence, not truth.
4. **Measurement** (`TierLedgerEntry`, `escalation_rate`,
   `thinking_lane_share`, `ledger_markdown`): the 80/90 boundary is an
   empirical number, logged to `~/workspace/model-behavior/LEDGER.md`.

No crypto, no randomness, no wall-clock reads in the policy. Time is
injected by callers.

## CLI (machine interface — no new Python glue needed)

    echo '{"task_class":"reasoning","task_id":"t-1"}' | twotier route
    # {"tier":"thinking","reason":"multi_step_reasoning","task_id":"t-1"}

    echo '{"status":"success","confidence":0.3}' | twotier escalate
    # {"decision":"escalate","reason":"low_confidence","new_depth":1}

    echo '{"brief":"Do X.","reason":"verifier_rejection","failure_note":"empty"}' \
      | twotier brief

`escalate` input schema: `status` (success|error), `confidence` (float,
optional), `verifier` (accept|reject, optional), `escalation_depth`
(optional, default 0), `confidence_threshold` / `max_escalations`
(optional overrides).

## Integration point

The Python router's `cascade` strategy (router.py) already does cheap-first
source failover. `twotier` formalizes the *model tier* dimension on top:
a lane brief declares `multi_step_reasoning` / `adversarial_verification` /
`novel_problem_class`; the driver calls `twotier route` to pick the lane
and `twotier escalate` after the fast attempt to decide on the second
chance. Escalation rate + lane shares feed the model-behavior ledger.

## Tests

`cargo test` — 22 tests: tier defaults fast, thinking triggers, escalation
fires on simulated failure / low confidence / verifier rejection, stays on
clean pass, budget exhaustion after one second chance, brief attachment,
ledger measurement functions.

## Build

    export PATH="$HOME/.cargo/bin:$PATH"
    cargo test && cargo build --release
