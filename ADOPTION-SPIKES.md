# Adoption sprint — spike evaluations (2026-10-10)

Read-only evaluations. No migration committed; each ends with a verdict.

## 1. Temporal (Rust SDK 1.0) as dispatch substrate — EVALUATE, don't migrate

**Finding:** The research is right that our dispatch loop reimplements ~15% of
Temporal (retries, dead letters, kill switch) while `crash-without-seal`
remains an open residual — exactly the failure mode durable execution
engines close. Temporal's Rust SDK hit 1.0 (~Sept 2026), matching the
"everything should be rust" directive.

**What would migrate:** the dispatch loop only (retries, timeouts,
dead-letters, kill switch, budget pacing). Tier semantics (T1/T2/T3),
checks, receipts, and the seal would stay as workflow code — they are the
novel part.

**Blockers to a real migration:**
- The driver is Python; Temporal's Python SDK exists but the directive is
  Rust-first — a real migration means the Rust driver rewrite (already on
  the horizon per the anti-layer discipline).
- Our dispatch is synchronous-batch (shadow/live runs), not long-lived
  workflows; Temporal's value (crash recovery, replay, versioning) pays off
  for the live multi-hour runs, less for sub-second shadow runs.
- The seal-time integrity audit (code_snapshot) is import-time-bound to the
  Python process; a Rust Temporal worker would need the audit reimplemented
  or kept as a Python activity.

**Verdict:** QUEUE behind the Rust driver rewrite. Do not migrate the Python
driver. When the Rust driver lands, build it on Temporal (or evaluate
Restate/DBOS then) from day one. The crash-without-seal residual stays open
until then — documented, not fixed.

## 2. fs-verity on lane run dirs — SPIKE

**Finding:** This VM's `/home/hatch` is **btrfs**. fs-verity is supported on
ext4 and f2fs; btrfs does not implement it (research note said XFS is a
dead end; btrfs is the same story). The `fsverity` userspace tool is absent.

**Verdict:** DEAD END on this VM. Do not pursue here. Revisit only if run
dirs move to ext4/f2fs. The in-process O_NOFOLLOW/FIFO/symlink refusal
(batch-16) remains the enforcement layer for mutable dev trees.

## 3. cosign sign-blob on per-run claim files — GAP RECORDED

**Finding:** `cosign` is not installed; not in ~/workspace/bin or PATH.
Per sprint rules, no unvetted binary installs.

**House context:** `~/workspace/bin/sign-receipt.sh` already wraps lane
receipts in the `lucidota-receipt/1` envelope via the Rust `pl` binary
(proof-ledger). AGENTS.md doctrine: no second envelope format.

**Reconciled path:** keep `lucidota-receipt/1` as the canonical seal.
Queue: (a) install cosign from the official release channel (needs Zack's
explicit approval per the no-unvetted-binaries rule); (b) then
`cosign sign-blob` the sealed run-receipt.json and store the bundle
alongside; (c) emit an in-toto/DSSE/SLSA **export** for interop without
replacing the house envelope.

**Verdict:** QUEUED on cosign availability. No code changes until then.

## 4. Rekor anchoring of the JSONL chain head — SPIKE

**Finding:** `rekor.sigstore.dev` is network-reachable (TLS OK), but both
`/api/v1/log/info` and `/api/v2/checkpoint` return 404 JSON — the v2
(Tessera) read path was not resolved in this spike. No entries were
submitted (correct: never submit without the signing story settled).

**Verdict:** QUEUE the anchoring spike behind (3). Design: per run, submit
the run-receipt hash as a hashedrekord entry after cosign signing; store
the returned UUID/indices in the run record. Alternatively stand up a
private Tessera log if public anchoring is unwanted (needs Zack's call).

## 5. SLSA v1.2 provenance predicate export — DESIGN QUEUED

**Design:** alongside `run-receipt.json`, emit `run-receipt.slsa.json`:
an in-toto Statement v1 with predicateType
`https://slsa.dev/provenance/v1`, `buildType`
`https://lucidota.dev/pipeline-run/v1`, subjects = artifact sha256
digests, `buildDefinition.resolvedDependencies` = the code-ref snapshot
(import-time digests), `runDetails.builder` = driver id + version.
All existing bespoke fields stay in run-receipt.json; the SLSA file is
an export, not a replacement. Queued behind (3) for signing.

## 6. OpenLineage RunEvents from krx-etl — DESIGN QUEUED

**Design:** in `krx-etl`'s `Pipeline::run`, emit OpenLineage RunEvents
(RunEvent: runId, job namespace/name, START/COMPLETE/FAIL) with facets
carrying our check results, drift verdicts, and manifest id. Marquez /
DataHub could consume lineage for free. Our structural hash-chained
lineage stays the enforcement; OpenLineage is the export. Small, additive
Rust change — good first Rust-side adoption when a krx-etl batch runs.

## 7. Python TR39 table — VERDICT: KEEP OURS

The vendored `pipeline/confusables.txt` (9685 lines) is generated from the
published UTS-39 confusables.txt (Unicode 16.0.0) with documented
hand-curated overrides — it IS the maintained upstream source, vendored.
No maintained Python TR39 package improves on this (the live options are
stale). Keep; refresh per Unicode version with the documented generator.

## Summary

| Item | Verdict |
|---|---|
| Temporal dispatch | Queue behind Rust driver rewrite |
| fs-verity | Dead end on btrfs VM |
| cosign signing | Queued on cosign availability (needs approval) |
| Rekor anchoring | Queued behind signing; v2 path unresolved |
| SLSA export | Design queued |
| OpenLineage (krx-etl) | Design queued |
| Python TR39 | Keep vendored UTS-39 (already the source) |
| DICP regrounding | SHIPPED (compute@57ca0ef) |
| mixed-script detection | Detector shipped; driver wiring queued |

---

## Phase B — driver.py work, DONE (batch 21 landed as 8a737c1 ~17:20 UTC; shipped in 589ecd0)

### B1. Receipt envelope: signature_scheme + in-toto export — SHIPPED
- `"signature_scheme": "ed25519"` added to the canonical run-receipt
  schema (discriminator for future hybrid ML-DSA; no format break later).
- `_write_run_files` auto-emits `run-receipt.intoto.json` at seal via
  `pipeline/receipt_export.py` (in-toto Statement v1 + SLSA provenance v1,
  dual sha256+blake2b-256 subjects, bespoke fields under namespaced
  `custom` key). Symlink-defended like the other run files. EXPORT ONLY.
- Proven: shadow e2e run sealed both files; receipt carries
  signature_scheme; plan warnings sealed in receipt plan section.

### B2. Deterministic-unit cache hook — SHIPPED
- `_DeterministicFileAdapter` now takes goal_text + code_ref_digest; the
  cache key binds (goal, artifact relpath, code-ref tree sha, artifact
  content sha256). Identical inputs → cache hit (result carries
  `cache_hit`); changed file → different key → miss. Stale bytes
  impossible by construction.
- Proven: miss→hit→changed-file-miss in adopt_phaseB_test.py (13/13).

### B3. Severity gate wiring — SHIPPED
- `driver_guards.handle_check` returns `{"action": "warn"}` for
  warn-severity failures (no dead-letter, no dl.jsonl write). The driver
  loop seals the verdict with outcome="warn", records it in the
  falsification log via `_record_check_warning`, settles completed, and
  continues — dependents proceed. Fail/unknown paths unchanged.
- Proven: guard-level tests (warn→warn, fail→dead_letter,
  unknown→dead_letter). Note: the driver's warn *loop branch* is
  code-reviewed but not e2e-exercised — no production check emits warn
  severity yet, and the seal-time live-object audit rejects the
  monkeypatch needed to force one. First check to use severity="warn"
  should add the loop-level integration test.

### B4. mixed_script_spans wiring — SHIPPED
- `_scan_mixed_script_spans` scans goal titles+bodies at plan time;
  hits are warn annotations (non-blocking) recorded in the falsification
  log (`plan-warn/mixed-script`) and carried in `plan["warnings"]`,
  sealed in the receipt.
- Proven: shadow e2e with a Cyrillic-homoglyph goal — falsification
  seq 241 recorded the hit, run proceeded, receipt sealed warnings.
