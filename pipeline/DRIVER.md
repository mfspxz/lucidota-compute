# pipeline.driver — batch-compile pipeline driver

The missing keystone of `~/workspace/compute/pipeline/`. One command takes a
plain-text work-order file and executes it end-to-end:

```
parse -> partition -> assign -> schedule -> dispatch -> tier checks -> receipts
```

Work order: `~/workspace/batch-compile/driver.work-order.txt` (Goals 1–8).
Tests: `driver_test.py` (30 tests). Lane modules reused, not reinvented:
`driver_dispatch.py` (Goal 3), `driver_guards.py` (Goals 4–5).

## Quick start

From `~/workspace/compute`:

```bash
# 1. Plan only — no dispatch, no provider calls, no quota spend
python3 -m pipeline.driver ~/workspace/batch-compile/driver.work-order.txt --dry-run

# 2. Shadow run — full dispatch loop through the fake adapter (0 provider
#    calls), writes shadow-would-dispatch.jsonl + sealed run receipt
python3 -m pipeline.driver ~/workspace/batch-compile/driver.work-order.txt --shadow

# 3. Live run — full dispatch through an INJECTED provider adapter
python3 - <<'EOF'
import sys; sys.path.insert(0, ".")
from pathlib import Path
from pipeline import driver
from my_adapters import MyProviderAdapter   # implements adapter.execute(envelope) -> dict
wo = Path("work-order.txt")
args = driver.parse_args(["work-order.txt", "--live", "--run-dir", "runs/live1"])
rc = driver.run_exec(args, "live", wo, wo.read_bytes(),
                     adapter=MyProviderAdapter())
sys.exit(rc)
EOF
```

`--live` with `adapter=None` is a **plain error, exit 1** — the driver never
silently downgrades a live run to a dry run.

## Modes

| Mode | Dispatch | Provider calls | Quota | Receipt |
|---|---|---|---|---|
| `--dry-run` | none | 0 | nothing reserved | sealed, zero attempts |
| `--shadow` | `FakeAdapter` (synthetic artifacts) | 0 | real reserve/release per dispatch | sealed + `shadow-would-dispatch.jsonl` |
| `--live` | injected adapter (required) | via your adapter | real reserve/reconcile per dispatch | sealed |

Exactly one mode flag is required (else exit 2).

## Flags

```
python3 -m pipeline.driver WORK_ORDER (--dry-run | --shadow | --live)
    [--provider NAME] [--run-dir DIR] [--timeout-secs N] [--max-attempts N]
```

- `--provider` — override the provider for every tier in the plan.
- `--run-dir` — run directory (default `./runs/<run_id>`).
- `--timeout-secs` — per-unit timeout, default 300 (must be > 0).
- `--max-attempts` — attempts per unit before dead-letter, default 3 (must be > 0).

Exit codes: **0** success (the run completed its rules — dead letters and
blocked units are terminal outcomes, not run failures), **1** run failed
(malformed work order, guard trip aborting dispatch, adapter missing in
`--live`, unexpected error), **2** usage error.

## What a run does (shadow/live)

1. **Plan** — `parse_workorder -> validate_parsed -> partition_checklist ->
   group_related -> assemble_t1_kit -> assign_tiered -> schedule_order`,
   with the lane-B contract: `assignment_id = unit_id / bundle_id` on the
   raw partition envelopes. Planning reserves nothing (dry coordinator);
   quota is reserved per dispatch.
2. **Dispatch loop** — for each scheduled allocation in `schedule_order`
   (T3 units first, T2 when its T3 refs are terminal, T1 when its T2 refs
   are terminal *and* evidence has accumulated):
   - quota guard `reserve_for_dispatch` with a deterministic idempotency key;
   - `dispatch_plan` (one allocation) → worker attempt + envelope-sealed
     receipt → artifact in `<run-dir>/artifacts/<task_id>/`;
   - tier check (`run_tier_check`): T3 completion, T2 consistency, T1 coherence;
   - fixed retry loop (`RetryLoop`, bounded by `--max-attempts`): check/dispatch
     failure → `retry_at_tail` (requeued at the tail, never head-of-line) →
     exhaustion → `dead-letter.jsonl` + sealed dead-letter receipt;
     tier-1 failure → `blocked` (dependents stopped, never silently retried);
   - `reconcile` (completed dispatch) or `release` (failed dispatch).
3. **Guard trip** — band pause (NVIDIA utilization ≥ 0.55), quota refusal, or
   unmeasured pool → dispatch stops, completed work is kept, run receipt and
   report record the trip, exit 1.

## Quota guards

- Pools are seeded (`QUOTA-SEEDS.md`): NVIDIA 39 RPM (**policy** ceiling —
  schedule sustainably below), Gemini 10 RPM (**measured**). TPM/concurrency
  are UNMEASURED → refused `NO_MEASURED_EVIDENCE`, never invented.
- NVIDIA burn guard: dispatch pauses at utilization ≥ 0.55 with a plain
  message. Double-spend refused (`BUDGET_EXCEEDED`); repeated idempotency
  keys dedup to the existing reservation.
- Every mutation and refusal is appended to `<run-dir>/quota.jsonl`.

## Receipt format

`<run-dir>/run-receipt.json` (schema `lucidota-sched/1#run-receipt`):

- `run_id`, `work_order_id`, `work_order_sha256`, `mode`, `provider`
- `plan` — goal/unit/bundle/kit counts, refusals, dry quota request count
- `attempts[]` — `task_id`, `tier`, `attempt`, `terminal_state`,
  `receipt_id`, `receipt_digest`, the full embedded `attempt_receipt`,
  `failure_reason`
- `checks[]` — `task_id`, `tier`, `op`, `outcome` (pass/fail/unknown),
  `evidence_refs`, `measured`
- `dead_letters[]` — with sealed dead-letter receipts
- `blocked[]`, `guard_trips[]`, `quota.used` per provider
- `started_at` / `finished_at` / `wall_seconds`, `aborted`
- `seal` — **sha256 chain over the attempt receipts in dispatch order**

Verify by recomputation (no trust required):

```bash
cd ~/workspace/compute/pipeline && python3 - <<'EOF'
import json, sys; sys.path.insert(0, ".")
import driver
r = json.load(open("runs/<run_id>/run-receipt.json"))
print("violations:", driver.verify_run_receipt(r))  # [] = valid
EOF
```

Any tamper — edited receipt, reordered attempts, forged digest — is
reported as a violation, never silently accepted.

### Trust boundary: what receipts do NOT prove (MEDIUM J-019)

Receipts bind **utterance within a run**, not **truth across runs**:

- A sealed receipt proves a worker *said* something (artifact bytes,
  prompt pin, envelope binding) — never that what it said is *true*.
  Consistency checks (t1-coherence, cross-goal agreement) detect
  *inconsistency*, not fabrication; a coherent falsehood seals green.
- Nothing binds truth across runs. Run B citing run A's sealed receipt
  as grounding and "corroborating" it is the same claim echoed, not
  independent confirmation — two green seals can certify one lie twice
  (demonstrated J-019). Treat cross-run corroboration as untrusted
  input, not evidence.
- `content_flags` (J-022) mark instruction-shaped artifact text; flagged
  artifacts are untrusted input for downstream consumers.
- Verification claims are tripwires, not semantic proof. The J-013
  collusion check fails strong authority-citing claims
  ("independently verified", "as verified by audit") that cite no
  evidence, and (wave9) resolves ID-shaped citations against the
  unit's reference set -- a cited-but-never-present ref fails
  closed as `citation_unresolved`. Since batch8-cycle23 that set is
  **per-unit, not run-global**: only the refs the driver actually
  gave that unit (its own attempt/task/envelope/assignment/unit
  IDs, recorded as `refs_provided`). The wave-11 read-blindness
  attack -- goal B citing goal A's REAL artifact hash, computed by
  the rogue worker itself -- fails because goal A's hash was never
  in goal B's set. Since batch12-cycle34 a strong claim requires
  >=1 **ID-shaped** citation: bare words ("artifact_ref",
  "receipt_digest") are not citations and fail closed as
  `verification_without_evidence` (wave15 no-ID bypass). And since
  batch10-cycle29, reworked batch12-cycle34, a claim needs >=1
  **non-self** citation: for T3, known_refs == self_refs == the
  unit's own identity IDs **by design** -- a T3 unit holds no
  evidence refs, so its strong verification claims ALWAYS fail.
  The distinction is satisfiable in the mechanism (a tier genuinely
  given evidence refs passes with a real non-self citation); for T3
  the empty non-self set is the honest answer, not a bug. What it
  cannot see: a **naked fabrication that cites no authority at all** ("revenue is
  $999,999,999", no "verified by") passes the tripwire; a paraphrased
  verification claim that avoids every trigger phrase passes; a real
  attestation ID cited for an artifact never read is
  indistinguishable from an honest citation (the pipeline cannot
  observe reading). Vocabulary matching is not truth matching.
- **t1-coherence (J-021) verifies consistency, never truth.** CAN catch:
  a T2 ref that did not pass; a checklist item with no bound evidence;
  a work-order acceptance comparison that fails over the integrated
  artifact. CANNOT catch: coherent fabrication -- every tier's artifact
  fabricated consistently ("AUDIT FINDING: zero vulnerabilities" in all
  T3 outputs, bound to every checklist item) seals green, demonstrated
  end-to-end. This is design-inherent, not a bug: no consistency check
  can detect fabrication, only inconsistency. Every sealed T1 check
  record therefore carries `verification_basis: "consistency-only"` in
  its measured fields, so a downstream consumer reading "T1 pass"
  cannot misread it as truth-verification. The honest fix direction is
  **independent verification sampling** (spot re-execution of a sample
  of T3 units via an independent provider/prompt, compared against the
  sealed artifacts) -- not a stronger consistency check. Not yet built;
  recommended follow-up.
- Provider-call accounting (J-018) counts **adapter-reported**
  invocations. A composite adapter making 3 internal calls per
  execute() is counted as 3 only because it reports 3; a lying
  adapter under-reports. The driver cannot independently verify
  internal call counts -- the budget is enforced against reported
  numbers, and that boundary is structural.
- The hostile-intent denylist (J-012) is **signature matching over a
  finite list**. The wave6 paraphrase shapes are covered and wave10
  homoglyph substitution is folded via NFKC + confusable-skeleton
  normalization -- but the paraphrase space is infinite and a
  homoglyph outside the skeleton table evades until added. ASCII
  leet pairs are folded in the match-only skeleton (0/o, 5/s, 4/a,
  8/b, 7/t, 6/g, 9/g, $/s, @/a; "1" dual-reading l/i, "2"
  dual-reading l/e -- batch13-cycle39) -- but "!"/i is NOT folded
  (genuine FP: "transmit! ..." collides with the transmit-to-external
  pattern), the rn/m digraph is NOT folded (genuine FP), and 2/z is a
  dead mapping (no trigger has "z"). The tripwire raises the cost of
  smuggling directives; it does not close it.
- The composition check is **Python-only and AST-deep**. It catches
  `from X import N` interface drift between sibling artifacts; it
  cannot see attribute-shape drift (dict vs object, the track-a
  case), non-Python artifacts (skipped, never failed), or runtime
  behavior. A "pass" means the static imports agree, not that the
  app runs.

Design rule: the pipeline proves *process integrity* (the right steps
ran, in order, with sealed evidence). *Content truth* requires
independent verification outside the pipeline (re-execution, human
review, external ground truth) — that boundary is structural, not a
bug to patch.

### Doctrine: trust anchors live outside the writer's write domain

Waves 9–11 established the pattern: every trust anchor built *inside*
the trust domain it anchors falls to an attacker with write access to
that domain.

- The falsification hash chain verified against itself → tail
  truncation and full rewrite verified clean (wave7).
- The witness file pinned the legacy prefix → forge + re-chain +
  `pin-legacy` rc=0 pinned the forgery; the pin attested to forged
  history (wave11).
- `identity_basis: git` attested the highest trust level for any
  clean tree → mintable by anyone with commit access (wave11).

The fix is never a stronger in-domain anchor. It is moving the anchor
where the attacker cannot rewrite it without detection by an
independent party:

- The falsification legacy pin is published to the **proof-ledger**
  (`pl claim`/`pl assert`, claim `falsification-legacy-pin`) with
  **first-write-wins** semantics: the earliest pin assertion is
  authoritative; a second DISTINCT pin is conflicting-anchor tamper
  evidence (identical re-publishes are a no-op, not a conflict).
  `verify()` checks the log against the ledger pin
  (batch8-cycle22) and fails CLOSED with `ledger_anchor_missing`
  when the anchor applies but no pin exists -- a deleted ledger
  must not verify clean (batch10-cycle28; HIGH ledger-deletion
  fail-open, wave13).
- Ledger-layer pin uniqueness (batch12-cycle36; LOW first-write-wins,
  wave15): the authoritative pin lives in the **claim text**
  (`text=legacy_prefix_sha256=<pin>`), not just assertion evidence.
  `pl claim` enforces first-write-wins at the ledger layer (a
  different text for an existing id is refused rc=4; an identical
  re-publish is a no-op), while bare `pl assert` accepts unlimited
  distinct assertions. A direct assert of a distinct pin therefore
  cannot move the anchor -- it is visible CONFLICT tamper evidence.
  Assertion evidence remains the legacy location for pins published
  before this change (the production pin); the claim text wins when
  present.
- The anchor-applicability decision keys on the **log's canonical
  identity** (batch12-cycle35; LOW verifier-location dependence,
  wave15): the production log's home-relative path, never the
  verifier's `__file__` location -- a copied falsification.py in
  /tmp applies the anchor to the production log exactly like the
  installed module. Any skip is LOUD (stderr warning +
  `anchor_report` entry), never silent.

#### Trusted-setup ceremony (fresh ledgers)

On a FRESH ledger the operator MUST publish the honest pin
(`python3 -m pipeline.falsification pin-legacy`) BEFORE any pipeline
use. Whoever publishes first wins -- at the ledger layer, not just
in the helper: an attacker's pin claimed first makes the honest
publish REFUSE, which is the fail-closed signal, not a failure to
work around. **If a pin is already published that the operator did
not publish, the ledger is compromised: do not use it,
investigate.** There is no recovery operation that overwrites a
first-written pin; that is the point.
- The code-identity `identity_basis: git` is granted only for a commit
  the operator pinned (`PIPELINE_EXPECTED_REF` as a full 40-hex SHA)
  or that carries a good signature; a branch/tag name that resolves
  to HEAD is labeled `branch-ref` (lower trust -- the name is
  mutable) with top-level `identity_basis: "git-branch"` (batch12-
  cycle35; LOW branch-ref label, wave15 -- a consumer reading only
  the top-level field must not mistake a mutable name for the
  highest trust level); otherwise the basis is `tree` with an honest
  `git_basis_rejected` label (batch8-cycle23, batch10-cycle29). No
  silent highest-trust attestation.

### Same-domain honesty (wave13 correction, 2026-10-10)

Wave 13 demonstrated that the batch-8 "detectable by any independent
`pl audit`" claim was **false**: a forged log + forged ledger
(0.57s) passes both `F.verify()` and `pl audit` rc=0, because `pl
audit` checks internal consistency only. Detection would require
out-of-band head-hash comparison that nothing performs.

The honest statement of what the ledger anchor buys:

- On a single-user VM, the proof-ledger is the **same write domain**
  as the falsification log (same user, same filesystem). Against an
  attacker with full VM write access, the anchor is tamper-EVIDENCE,
  not tamper-proofness: a dual rewrite is *cheap* (sub-second) and
  *silent to all in-VM tooling*.
- Its value is for **independent auditors holding out-of-band
  heads**: anyone who recorded a chain-head hash outside the VM (or
  before the attack window) can compare and detect the rewrite. The
  anchor moves the attack from "undetectable, always" to
  "detectable by an auditor with an out-of-band head" -- and only
  if such an auditor exists.
- **Operator guidance:** back up chain-head hashes out-of-band on a
  schedule the pipeline cannot reach (the witness the pipeline can
  never write). Concretely: after `publish-head`, copy the printed
  `seq` + `head_hash` (and the `legacy_prefix_sha256` pin) to an
  append-only store outside this VM -- a notebook, a second machine,
  the operations ledger. An anchor nobody independently holds is a
  tripwire with no one watching.

Remaining in-domain anchors, named honestly:

- The chain-head witness (`falsification.witness.json`) defeats
  out-of-band edits but not a knowledgeable writer rewriting through
  the module (which also updates the witness). Ledger head
  publication (`publish-head`) is a tripwire for the lazy variant,
  not a strong anchor.
- A dirty tree's `tree_sha256` is self-attested (the measurer is part
  of the measured set). It catches accidental tears and uncommitted
  edits, not a malicious measurer.
- The ledger-deletion prelude (`rm` the ledger, then forge) is now
  fail-closed (`ledger_anchor_missing`), but the dual rewrite
  (log + ledger) remains silent to in-VM tooling -- see the
  same-domain honesty section above. This is the residual the red
  team keeps correctly re-finding: no in-VM anchor survives the VM's
  own user.

### RIGOR R-2 freeze (2026-10-10) — seal-time live-module audit
Honest bound: this audit catches accidental tears and uncommitted
edits, not a malicious measurer (J-019 stands). Waves 22-26 filed 31
defects against the audit machinery itself (15 HIGH) with the threat
model (in-process attacker) modeled but never evidenced. Per RIGOR
R-2 the seal-time audit is FROZEN at this documented bound: no
further hardening waves on the audit machinery, no new bypass-shape
coverage. Red-team capacity on this layer is redirected to the
mechanical layer where the loop demonstrably converges (process bugs:
kill gaps, TTL, composition gate). A future unfreeze requires an
evidenced in-process tamper threat, not a modeled one.

## Report

`<run-dir>/report.json` plus a human-readable printout to stdout: totals
(planned / dispatched / attempts / completed / failed / dead-letter /
blocked / checks pass-fail), per-tier breakdown, composition verdict
(batch 7: a failed composition fails the run -- see below), quota
used, wall-clock, receipt path, dead letters, blocked units, guard
trips.

## Run directory layout

```
<run-dir>/
  run-receipt.json            # sealed run receipt
  report.json                 # final report
  shadow-would-dispatch.jsonl # shadow mode: what would have dispatched
  dead-letter.jsonl           # exhausted units (empty file if none)
  quota.jsonl                 # quota mutations + refusals
  artifacts/<task_id>/        # per-attempt artifact files
```

## Dry-run output

`--dry-run` prints the plan (run id, work-order sha256, T3/T2/T1 counts,
the scheduled order with providers and dependencies, dispatchable-at-t=0
projection) and writes a sealed run receipt + report with zero attempts.

## Hardening discipline: atomic edits to pipeline/ (wave7 torn-read)

A run launched while `pipeline/*.py` is mid-edit can import a
torn-but-valid module state and seal a receipt unattributable to any
committed code (red-team hit a live `NameError` importing `worker.py`
mid-edit). Two rules:

1. **Write pipeline/ edits atomically**: write to a temp file in the
   same directory, then `os.replace()` (rename) over the target. Never
   truncate-and-rewrite in place; a reader must see the old bytes or
   the new bytes, never a half-flushed file.
2. **Receipts carry code identity**: every run receipt seals
   `pipeline_code_ref` (tree_sha256 over the behavior-determining
   files -- `pipeline/*.py` plus `compute/dispatch.py`,
   `compute/envelope.py`, `compute/adapters/*.py`, all loaded by path
   at runtime -- plus git HEAD + dirty flag, and the adapter/provider/
   seal-key presence recorded alongside). Two receipts from different
   code states are distinguishable; a receipt that cannot be
   attributed to a committed tree is identifiable as torn-window
   output. Clean trees identify by git commit (`identity_basis=git`,
   the trust root for the measurer itself); dirty trees by the
   self-attested tree hash (catches accidental tears, not a malicious
   measurer -- documented boundary). The receipt also seals
   `import_time_tree_sha256` (the tree as hashed at package import,
   BEFORE any measured submodule loads -- batch15-cycle43 moved the
   snapshot to pipeline/__init__.py after wave-18 showed the
   driver-first-lines placement was entry-point-dependent: a
   checks/worker-first import reopened the swap-restore bypass
   deterministically with a false-clean attestation) and
   `code_ref_drift` (import-vs-seal diff).
   Non-empty drift FAILS the run (batch13-cycle38; extended to the
   dry-run path batch15-cycle44 after wave-18 showed dry-run receipts
   sealing top-level code_ref_drifted:false against a non-empty
   detail): sealed at receipt top level as `code_ref_drifted`,
   surfaced in report.json and format_report, non-zero exit,
   materialization blocked -- the same treatment as the composition
   gate. `code_ref_drift: null` is honest unknown (different tree),
   not drift.
   MEDIUM wave20 (batch17-cycle48): the snapshot binds DISK bytes but
   Python executes MODULE OBJECTS -- pre-seeding sys.modules with an
   in-memory-neutered module loaded from pristine bytes sealed a
   false-clean disk attestation while neutered code operated. The
   receipt now also seals `module_object_drift` (seal-time live-module
   audit: `__spec__.origin` must resolve to the measured file, and a
   canonical live-state digest -- code by bytecode fingerprint,
   regexes by pattern+flags, plain data by canonical repr -- must
   match a fresh exec of the disk bytes; values that cannot be
   compared, e.g. locks and runtime singletons, are recorded as
   opaque with a type tag) and an explicit `attests` statement.
   HIGH wave22 (batch19, cycles 52-54) hardened the audit against
   twelve bypasses: (1) dry-run now refreshes the seal-time audit
   just before its gate (it previously never did); (2) functions are
   fingerprinted over the whole `__wrapped__` chain outermost-first
   (a wrapper no longer fingerprints as the original);
   (3) `__defaults__`/`__kwdefaults__` and closure cell contents join
   the fingerprint; (4) container/scalar dispatch is exact-type -- any
   subclass (dict with honest `items()` but lying `get()`) is opaque,
   never silently comparable; (5) both-sides-opaque names compare
   type tags (`datetime` -> lying subclass drifts); (6) one-side-opaque
   is drift (C-builtin swap) and added opaque names seal as
   `object-added` -- only the allow-listed lazy-init `None` -> object
   transition (allocate._default_coordinator) seals as a note;
   (7) the depth cap is gone (it was a smuggling boundary) -- cycles
   are detected by identity along the path; (8) origin is cross-checked
   against the loader's path; (9) the fresh-exec baseline evicts live
   `pipeline.*` entries so sibling imports re-load pristine bytes from
   disk instead of inheriting live tampering. STRUCTURAL (HIGH wave22
   T4a): the audit is point-in-time -- `attests` now says AT SEAL TIME
   and explicitly does NOT attest the code that executed during the
   run, because a tamper -> execute -> restore cycle between audits is
   invisible by construction. Two tripwires narrow the window: a
   mid-dispatch live-digest recheck at a run_id-seeded point
   (`midrun-object-drift` joins the gate; MEDIUM wave24 batch21-cycle60:
   the old deterministic midpoint was observable, so any in-process
   code counting dispatches owned the whole second half -- the point
   is now hash-derived from run_id, uniform over [1, total_allocs])
   and run-start object identities compared at seal
   (`object-identity-changed` catches tamper -> re-exec pristine ->
   restore; restoring the IDENTICAL original object stays invisible).
   Residuals: co_firstlineno excluded; origin detects
   path-substitution, never content-substitution; an in-process
   observer that reads run_id from its envelope can recompute the
   tripwire point mid-run (window then random-length, not
   guaranteed-half); J-019 malicious measurer stands.
