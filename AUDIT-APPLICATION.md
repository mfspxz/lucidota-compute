# AUDIT-APPLICATION — compute (brutal-audit rollout, slice 1/8)

**Date:** 2026-10-10 ~15:00 PDT. **Lane:** brutal-audit slice 1/8.
**Applies:** `~/workspace/dogfood/audit/RIGOR-AUDIT.md` (R-1..R-12) +
Zack's standing rigor doctrine (rigor_policy.yaml, SCHEMA-MAP.md).

## R-1 — fix claims instance-only; one book for claims and defeats
APPLIED via the doctrine's compiled gate. `pipeline/falsification.py`
`append()` now enforces `rigor_policy.yaml` fail-closed:
kind=fix-claim requires claim_id + evidence refs, scope defaults to
`INSTANCE_ONLY`; `CLASS` scope requires all four closure gates
(original_reproducer, adversarial_variants, prior_bypass_corpus,
independent_review). Bypass records go through kind=claim-supersede
with supersedes_claim_id + defeating_probe_ref — the SAME book, the
original receipt preserved, never edited. (My task's
"SUPERSEDED-BY-BYPASS" term maps to the doctrine's claim-supersede.)
CONVERGENCE: this file briefly carried a parallel freeze
(VERDICT_ENUM/status synonyms); removed same-turn — rigor_policy is
the single schema authority (two frozen schemas = the drift R-9
forbids). 9 new gate tests in falsification_test.py, all green.

## R-2 — honest bounds on the seal-time audit
APPLIED. DRIVER.md already documented the bound ("catches accidental
tears and uncommitted edits, not a malicious measurer"; J-019
stands). Added an explicit R-2 FREEZE section: no further hardening
waves on the seal-time audit machinery past this bound; red-team
capacity redirects to the mechanical layer where the loop converges.
Unfreeze requires an evidenced in-process tamper threat, not a modeled
one. Doc-level (no code to freeze — the bound was already honest).

## R-3 — out-of-band head copy
APPLIED. `~/workspace/dogfood/audit/oob-heads/compute.json` now holds
seq=250, head_hash=8b1e7b95…, legacy_prefix_sha256=44dcdeca… with
policy README (pipeline never writes there; parent-agent refresh
only). Documented the same-VM limitation honestly: a VM-wide writer
can forge the copy too — missing/stale checkpoint downgrades
integrity claims to UNKNOWN, never PROVEN. integrity_status() in
rigor_policy.py implements the UNKNOWN rule in code.

## R-4 — backlog triage
PARTIALLY APPLIED. Mechanism landed: wont-fix decisions are filed as
kind=triage entries with decision=wont-fix + wont_fix_reason +
complexity_budget (documented in falsification.py's schema note; the
verdict enums stay clean). Full triage of the 41 OPEN-status legacy
entries NOT done this pass — queued, needs the red-team loop's
adversarial sign-off per wave-27 closure accounting. Standing HIGHs
live in the dogfood defect register; triage recorded in that repo's
AUDIT-APPLICATION.md.

## R-5 — signature games best-effort
APPLIED. checks.py now carries an R-5 cap block over the J-008/J-012
machinery: both declared best-effort tripwires with a FIXED complexity
budget — no new strip/denylist shapes, no new hardening waves after
2026-10-10. New coverage comes only from structural answers
(independent verification sampling, provider-side usage
reconciliation, byte-level artifact framing).

## R-6 — detectors: named consumer + gate
APPLIED (audit, not new gates). Detector inventory:
- code_ref_drift — consumer: seal path; enforcement: FAILS THE RUN
  (batch-13 gate). Compliant already.
- composition gate — consumer: seal path; enforcement: run fails rc≠0,
  materialization blocked. Compliant already.
- content_flags (worker.scan_artifact_text) — consumer: sealed attempt
  receipt + report.json (operator-visible); enforcement: NONE.
  Declared AUDIT TRAIL, not a control, in the docstring.
- mixed-script spans (driver._scan_mixed_script_spans) — consumer:
  falsification log (plan-warning entries) + plan warning list;
  enforcement: warn policy (sealed, non-blocking). Declared AUDIT
  TRAIL, not a control, in the docstring.
No detector with literally zero consumers was found; the two
warn-class tripwires are now explicitly labeled so future entries
about them can't masquerade as controls. No enforcement semantics
changed (behavioral changes need red-team sign-off per R-7).

## R-7 — property vs change-detection tests
APPLIED. New `pipeline/TESTING-DOCTRINE.md`: property tests state
invariants without implementation terms and must NEVER be rewritten to
match new behavior without adversarial sign-off; change-detection
tests are explicitly labeled and may move with the code; new tests
declare their class. The batch-21 ph_cycle48/53-vs-52 knock-on is
cited as the motivating failure. Per-batch classification of the
existing suite is queued (not done this pass).

## R-8 — no unsigned "provenance"
APPLIED. `pipeline/receipt_export.py` in-toto export now carries
`"signed": false` and `"verificationPower": "NONE"` in
buildDefinition.internalParameters, plus a module-docstring
declaration that the file is interop packaging with zero verification
power (no cosign/Rekor — queued behind Zack's approval; appearance
integrations out of scope per doctrine).

## R-9 — frozen schema
APPLIED via rigor_policy.yaml enforcement (evidence_verdict
[PROVEN, DISPROVEN, UNKNOWN], work_status [DONE, IN_FLIGHT, QUEUED,
BLOCKED]; prose statuses rejected fail-closed; sealer-owned chain
fields rejected as history-rewrite attempts). Legacy entries
grandfathered — no rewrite API exists. Legacy prose-status mapping
documented in falsification.py comments.

## R-10 — live record-keeping
APPLIED. Found the production log being raw-appended by lanes: line
249 (batch22-followup fix-verification, unchained) and line 251 (a
synthetic J-999 TEST entry raw-appended by a concurrent lane AFTER
this pass began). Both are permanently flagged by verify() (correct —
the breaks are real). Filed seq-250 chain-hygiene entry via the
module documenting the convention violation with honest limitation
(benign raw append vs tamper indistinguishable → UNKNOWN for that
line). The raw-`>>` convention cannot be enforced by the module;
operator discipline issue, recorded.

## R-11 — explicit UNKNOWN list
- Whether any production run has ever been tampered with in-process:
  UNKNOWN (J-019 threat modeled, never evidenced).
- Whether the 249-entry legacy chain matches what was originally
  written: UNKNOWN for the pre-chain prefix beyond the witness pin
  (the pin is trusted-setup; no external auditor has confirmed it).
- Line 249's provenance (benign raw append vs tamper): UNKNOWN.
- Line 251's author/lane: UNKNOWN (synthetic J-999 test entry).
- Actual machine security (pipeline functional correctness): UNKNOWN —
  this pass covered the rigor machinery, not pipeline correctness.
- Whether all 41 legacy OPEN-status entries are still open: UNKNOWN
  (triage queued).

## R-12 — no unsourced footnotes
The RIGOR-AUDIT's batch-21 proof-c58 "1/12 honest-tree flake" was
searched for in falsification.jsonl, the defect register, the
scoreboard, and wave-25/26 scratch — NOT FOUND. Recorded here as
UNVERIFIED until the parent sources it. No new oral claims added by
this pass.

## Wont-fix list (R-4)
- (none filed this pass; mechanism ready — kind=triage,
  decision=wont-fix + wont_fix_reason + complexity_budget)

## Tests
- pipeline/falsification_test.py: 21/21 (12 pre-existing + 9 new
  policy-gate tests) — measured.
- pipeline/rigor_policy_test.py: 19/19 (other lane's; verified my
  edits didn't break it) — measured.
- pipeline/adopt_phaseB_test.py: included in the 36-run batch, green —
  measured.
- pipeline/checks_test.py + worker_test.py: 86/86 — measured.
- Full compute suite: NOT run (large; targeted crates only, per task).

## Commits
- 0ac5274 — schema-gate convergence + R-2/R-5/R-6/R-7/R-8 +
  oob-heads + TESTING-DOCTRINE.md + AUDIT-APPLICATION.md (this pass).

## Cross-lane notes
- rigor_policy.py / rigor_policy.yaml / rigor_policy_test.py are
  ANOTHER lane's uncommitted work (doctrine compiler). I did not
  commit or modify their files; I converged my schema work to their
  gate and verified their tests still pass. Their DIVERGENCE NOTE
  asks for a parent merge decision — this document records it:
  rigor_policy is the single schema authority.
- pipeline/dead-letter.jsonl modification predates this pass (not
  mine; left uncommitted).
- A concurrent lane raw-appended a synthetic J-999 test entry (line
  251) mid-pass; left in place, recorded above.
