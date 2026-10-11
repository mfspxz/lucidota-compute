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

---

## Round 3 (2026-10-11): checkpoint-vault refresh — event-driven ownership

**Change (owned by this lane, code lives in `~/workspace/bin`):**
`checkpoint-vault-refresh.py` is now the single authorized writer to
`~/workspace/checkpoint-vault/`, driven by eventd watch `checkpoint-refresh`
(file watch on `~/workspace/compute/falsification.jsonl`, debounce 180s).
No timers, no crons. eventd.toml change is in `~/workspace/eventd/` (not a
git repo — config lives with the daemon, noted here for provenance).

**Rigor disposition (this repo's side):**

| Finding | Disposition | Summary |
|---|---|---|
| R-3 | Applies | The refresh action READS this repo's falsification chain (tail seq + head + legacy prefix via the module's own functions) and the proof-ledger; it never writes to either. The vault is outside all pipeline write paths — verified: zero references to `checkpoint-vault` in the pipeline source tree (write-path guard in the script enforces this fail-closed on every run; refusal path measured). |
| R-9 | Applies | The lane's test entry below passed the rigor gate (typed verdicts, no sealer-owned fields); clearly labeled as a checkpoint-refresh live-fire test. |

**Measured evidence (this pass):**
- Watch fired on live chain growth: `checkpoint.refresh` event in the eventd outbox (watch_id `checkpoint-refresh`, exit 2) → bundle `CHECKPOINT-2026-10-11T0416.json` pinned seq=262 honestly (verify BROKEN line 249, integrity MISMATCH — stale seq-195 published head).
- Live-fire test: appended test entry `test/ckpt-refresh-fire-20261011` via `pipeline.falsification.append` → after debounce the watch refreshed the vault to the new tail (see lane report for outbox evidence).

**Standing residual:** the falsification chain remains non-clean at HEAD (line 249 unchained raw append — owner lane's repair item, still live); the vault pins that broken state honestly. Same-VM boundary unchanged: true independence needs the operator's notebook/second machine.

## Brutal-audit rollout round 3, lane 3 — A12 class-closure denial (2026-10-10 ~21:10 PDT)

**Scope:** `falsification.jsonl` seq 263 (new).

**R-1 — class-closure denial in the same book.** Appended via
`pipeline.falsification append` (module, never raw `>>`):
`claim_id=class-closure/A12-ipc-replay-denial-2026-10-10`,
kind=class-closure-denial, evidence_verdict=PROVEN, work_status=QUEUED,
class_scope=instance-only. Records: A12 (IPC call replay) class closure
DENIED — the round-2 re-attack wave's `w2_a12_window_eviction` probe
RESIDUAL-CONFIRMED (nonce evicted after NONCE_WINDOW+32 = 8224 fresh calls
replays clean, exactly as `security/ipc/BOUNDS.md` documents), while
cross-connection replay, malformed nonces (8/8), and cross-principal nonce
reuse all HELD. Entry carries what-held, the residual, why the residual
blocks closure (one mutated variant empirically defeated the class claim;
three HELD probes promote the instance, not the class), and the
revisit requirements (eliminate the residual, fresh scheme-knowing
adversarial wave, all four closure gates). Mirror note: dogfood register
entry #168 (NOTE-admin).

**Integrity note:** `verify()` after this append reports line 249 (known
grandfathered scar, lane 2, DEFINED status) plus a NEW live break —
line 262 entry_hash mismatch (entry content altered after sealing; a
concurrent lane-1 entry, not this lane's). Flagged to the parent; this
lane's seq 263 chains cleanly and is not the cause.

**Tests:** `python3 -m pipeline.falsification append` — schema gate
passed; entry sealed as seq 263 (entry_hash b7625a40…).

## Brutal-audit rollout round 3, lane 9 — re-seal seq 262 (chain integrity repair, 2026-10-10 ~22:00 PDT)

**Scope:** `falsification.jsonl` seq 265 (new).

**Repair.** verify() reported `line 262: entry_hash mismatch` on the F-RT3
class-closure entry (lane 1, commit `3eb9406`, claim_id
`closure/F-RT3-airgap-chunk-tag-2026-10-10`). Diagnosis: NOT content
tampering — line 262's bytes are byte-identical between `3eb9406` and HEAD.
The stored seal `e0ebe8ad…` was computed at append time with a non-module
canonicalization that does not match the module's `_entry_hash` over
`{schema,seq,prev_hash,chained_at,entry}`; the module recomputes
`bf05bc04…` → mismatch. History is append-only and fail-closed: line 262
was NOT rewritten. Instead seq 265 (`claim_id=reseal/falsification-seq-262-2026-10-10`,
kind=chain-reseal) was appended via the module's own append path (the
module's canonicalization is the reference the seal must match), and it:
(1) references seq 262; (2) declares the F-RT3 class-closure claim
UNCHANGED (lane-1 round-3 report — chain closure held, airgap-toolkit
commits `3222f9b`+`b1f79a2`, 20/20 closure tests green, 200/200 randomized
scheme-knowing attacks fail closed); (3) declares seq 262's seal INVALID
(mis-sealed at append, content verified untampered via git byte-identity);
(4) marks 262 SUPERSEDED-BY-RESEAL with the link to seq 265.

**verify() before/after.** BEFORE: `line 249: unchained entry after chained
entries` (grandfathered scar, seq 260) + `line 262: entry_hash mismatch`.
AFTER: verify() still mechanically reports both — a mis-sealed entry is
hash-mismatched forever by design; the repair is documentary, not
mechanical. The defined end state: the violation list is
[249 = grandfathered scar (seq 260), 262 = documented mis-seal (re-sealed
by seq 265)]; nothing new appeared, nothing was forced. Integrity status
remains MISMATCH vs the ledger-published head (head published at seq 261,
log tail now 265 — ledger-head tripwire, lane-5 coverage).

**Prose generation:** DeepSeek deepseek-flash attempt (temp 0.1) CoT-leaked;
fell back to `direct` authoring. Leak logged in
`~/workspace/model-behavior/LEDGER.md` (2026-10-11T05:1xZ entry).
