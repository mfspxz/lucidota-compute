# COMPUTE GOVERNOR — THREAT MODEL

**Status:** Security evidence for the court's SECURITY gate (constitution adversary U).
**Scope:** `~/workspace/compute/` — trust-file writes, budget bands, campaign/priority
minting, dispatch completion, ledger append, governor decision integrity, registry
attestation, NVIDIA rate limiting.
**Doctrine:** "Secure" without a threat model is not an engineering claim. Every
boundary below names its attacker and its residual risk.

Primary attacker: **a misbehaving or compromised worker** (Muse, a subagent, or any
code running as the workspace user). It can write files, craft task extras, call
module APIs, and replay captured data. It cannot break OS process isolation or
cryptography (sha256).

Out of scope (documented, not defended): root-level filesystem rewrite (attacker
with uid 0 rewrites files AND seals — requires OS-level WORM, not implemented);
physical machine compromise; the NVIDIA provider itself turning malicious.

---

## TM-1 — Trust-file forgery (registry.json, capability.json, budget.json)

- **Asset:** routing decisions. capability.json quality/reliability scores feed rank
  element 3; registry.json measured capacities feed feasibility; budget.json sets
  spend ceilings.
- **Attacker:** compromised worker with workspace file-write access.
- **Capability:** arbitrary file writes, including seal sidecars.
- **Trust boundary:** the sealed file set. Unsealed bytes are untrusted input.
- **Attack surface:** `capability.json` (quality inflation steers NVIDIA selection),
  `registry.json` (fabricated measured capacity), `budget.json` (raised estimate).
- **Assumption:** sha256 is preimage/2nd-preimage resistant; the attacker cannot
  rewrite a file AND its seal without detection unless it also rewrites the seal
  (see residual risk).
- **Desired property:** any post-seal modification is detectable; any decision made
  under modified inputs is non-replayable against the sealed state.
- **Attack method:** flip quality score 0.583→0.99 in capability.json; re-run
  `decide()` and compare `capability_hash`.
- **Evidence:** `integrity.seal()`/`verify_seal()` (16/16 integrity_tests);
  `router._decision_hash` covers canonical capability content (test O:
  content change → different hash); `verify_receipt()` binds receipts to sealed
  files (`sealed_ok`, `replayable` reported separately).
- **Residual risk:** seal sidecars are plain files — an attacker who rewrites the
  trust file can also rewrite its `.sha256`/`.seal.json`. This raises the bar from
  silent steering to seal forgery, but true WORM semantics need OS enforcement.
  Detection is retrospective (verify_seal at audit/replay time), not preventive.

## TM-2 — Budget band escalation

- **Asset:** scarce NVIDIA quota (5,000 estimated lifetime calls), banded reserves
  (60% normal / 20% debugging / 10% architecture / 10% research).
- **Attacker:** worker crafting `task.extra`.
- **Capability:** arbitrary task-extra fields.
- **Trust boundary:** `budget._category()` — only governor-minted reserve strings
  cross bands.
- **Attack surface:** `extra['reserve']`, `extra['emergency']`, `extra['purpose']`.
- **Assumption:** the worker is untrusted for self-classification; only the
  governor (or Zack) may mint `reserve_authorized_by='governor'`.
- **Desired property:** unminted tasks can never spend above the normal-operations
  ceiling, regardless of extra fields.
- **Attack method:** `reserve='capability_research'` + `purpose='benchmark'` with
  empty characterizes → `_category()` must return `normal_operations`
  (RT-B6, RT-SEC-NEW-1).
- **Evidence:** `budget.check()` band ceilings; threat_tests TM-2 (minted vs
  unminted); `budget_lock()` (fcntl) closes the check→execute race on the
  governed path.
- **Residual risk:** direct `execute()` callers bypass the lock (RT-C10 PARTIAL);
  the 5,000 estimate itself is UNVERIFIED provider data; band accounting is a
  single global counter, not per-band strict accounting.

## TM-3 — Priority / campaign self-minting

- **Asset:** allocation priority (rank element 1, outranks quality/cost) and the
  trivia-gate exemption (campaigns bypass I8 for legitimate research).
- **Attacker:** worker crafting `task.extra`.
- **Capability:** arbitrary `priority`, `campaign`, `characterizes_source` strings.
- **Trust boundary:** governor minting. `priority_minted_by='governor'` is the only
  path to P0/P1; `campaigns/*.json` on disk is the only valid campaign set.
- **Attack surface:** `extra['priority']`, `extra['campaign']`,
  `extra['characterizes_source']`.
- **Assumption:** the worker will try to launder preference through metadata
  (proven by red team B).
- **Desired property:** unminted P0/P1 degrade to P2; unrecognized campaign strings
  are ignored and noted; bare `characterizes_source` without a cell list is ignored.
- **Attack method:** `priority='P0'` unminted → expect P2; `campaign='lol'` with
  value 0.1 → trivia gate still blocks NVIDIA; `characterizes_source='nvidia/'`
  with no cells → flag ignored.
- **Evidence:** `router._production_priority`, `_valid_campaign`, characterizes
  gate (governor tests L, M, N, Q, R).
- **Residual risk:** minting itself is a string comparison — any code path that can
  set `priority_minted_by='governor'` in extras bypasses it. There is no
  cryptographic mint; the defense is convention + code review, not authority.

## TM-4 — Dispatch completion forgery

- **Asset:** proof that allocated work was actually performed (the
  decision→execution→verification chain).
- **Attacker:** worker holding a dispatch_id (or guessing one — uuid4 hex).
- **Capability:** calls `complete_dispatch()` with attacker-chosen artifact path.
- **Trust boundary:** the artifact must exist on disk and is sha256-hashed into
  the receipt at completion time.
- **Attack surface:** `dispatch.complete_dispatch(dispatch_id, artifact_path, ...)`.
- **Assumption:** the attacker cannot predict another dispatch's uuid4 id;
  the attacker CAN complete its own dispatch with a garbage artifact.
- **Desired property:** no artifact → loud refusal; double completion → refusal;
  unknown id → refusal; completed artifact hash is bound in the receipt.
- **Attack method:** complete with nonexistent path → `FileNotFoundError`;
  complete twice → `RuntimeError`; complete unknown id → `KeyError`.
- **Evidence:** dispatch.py state machine (22/22 dispatch_tests); `reconcile()`
  expires stale dispatches and files falsification records.
- **Residual risk:** NO authentication on who completes a dispatch — any holder of
  the id can complete it (fine for single-operator; needs capability check
  multi-actor). A garbage-but-existent artifact passes the existence check;
  content verification is the verifier's job, not dispatch's.

## TM-5 — Ledger tamper / history forgery

- **Asset:** historical truth — executions, observations, falsifications.
- **Capability:** file writes to `executions.jsonl`, `falsification.jsonl`,
  `routing-observations.jsonl`.
- **Trust boundary:** the hash chain. Each record commits to all previous records.
- **Attack surface:** appending forged records; modifying history; truncating logs.
- **Assumption:** sha256 chain; attacker writes are visible as chain breaks.
- **Desired property:** any modification of a chained record is detected at the
  exact line; truncation is detected via seal record-counts; forged suffix
  records are rejected.
- **Attack method:** flip one byte in a chained line → `verify_chain` returns
  `(False, line)`; truncate → seal count mismatch; append unchained record
  post-chain → rejected.
- **Evidence:** `integrity.append_chained`/`verify_chain` (16/16 tests);
  `court.record_falsification` chains; `ledger.record` chains.
- **Residual risk:** legacy pre-chain prefix records are committed by genesis
  anchor but not individually chained; truncation to a shorter *valid* prefix is
  detectable only via seal counts, not the chain itself; no signed timestamps
  (wall-clock is untrusted).

## TM-6 — Governor decision replay / receipt forgery

- **Asset:** decision integrity — "this decision was made under these inputs".
- **Attacker:** anyone replaying a stale receipt or forging one.
- **Capability:** captured receipts, modified trust files.
- **Trust boundary:** the decision hash covers task + registry content +
  capability content + policy content + quota + time + outcome.
- **Attack surface:** `router.decide()` receipts; stale `quota_before` reuse.
- **Assumption:** identical inputs → identical hash (determinism); any input
  change → different hash.
- **Desired property:** a receipt is replayable only when the sealed trust files
  still match the receipt's hashes; quota is read once per decision (no TOCTOU).
- **Attack method:** tamper capability.json after decide → `verify_receipt`
  reports `replayable=False`; forge receipt with bogus hash → `hash_match=False`.
- **Evidence:** `_decision_hash` covers all decision inputs (test O);
  single quota read in `decide()` (RT-A2 fixed); `govern()` routes through
  `decide()` (RT-A3 fixed).
- **Residual risk:** receipt does not bind the *executor* — a valid receipt says
  what was decided, not who executed it; `execute()` with a stale decision
  bypasses the budget gate (RT-C10 PARTIAL).

## TM-7 — Registry self-attestation

- **Asset:** the measured-capability claims that gate feasibility.
- **Attacker:** code calling `registry.register()` with fabricated measurements.
- **Capability:** arbitrary ComputeSource objects with `measured=` values.
- **Trust boundary:** `registry._verify_source()` — measured requires resolvable
  evidence_ref (existing file or ledger exec-id).
- **Attack surface:** `registry.register()`; direct `registry.json` writes.
- **Assumption:** evidence_ref strings are checkable; attackers will fabricate
  plausible-looking provenance.
- **Desired property:** unresolvable evidence → demoted to declared (never
  measured); demotions are chained into `registry-changes.jsonl`.
- **Attack method:** register source with `measured=999999`,
  `evidence_ref='/nonexistent'` → stored with `measured=None`.
- **Evidence:** `_verify_source` demotion (22/22 registry_tests);
  `verify_evidence()` audit report.
- **Residual risk:** direct `registry.json` writes bypass `register()` entirely —
  the seal (TM-1) is the backstop, and it is retrospective; a *resolvable but
  false* evidence_ref (real file, wrong claim) is not detected — content
  verification of evidence is future work.

## TM-8 — NVIDIA rate-limit bypass

- **Asset:** provider relationship — 39 RPM hard ceiling.
- **Attacker:** buggy or aggressive worker code issuing calls in a tight loop.
- **Capability:** direct adapter calls bypassing the limiter.
- **Trust boundary:** `nvidia_rpm.acquire()` — token bucket, fcntl-locked state,
  injectable clock for tests.
- **Attack surface:** `adapters/nvidia.py execute()` if called without acquiring.
- **Assumption:** the limiter is called on every governed NVIDIA execution path;
  the provider's true limit is ≤ 39 RPM (if lower is observed, `set_rpm_limit`
  lowers it).
- **Desired property:** call #40 in any rolling 60s window is impossible through
  the governed path.
- **Attack method:** 39 acquires at t=0 → 40th returns False; acquire at t=61 →
  True again.
- **Evidence:** `nvidia_rpm` token bucket (deterministic, tested).
- **Residual risk:** the limiter is advisory — direct `adapters/nvidia.py`
  calls that skip `acquire()` are not physically prevented; enforcement lives
  in the governed path (`execute_with_fallback`), not in the adapter.

---

## RESIDUAL RISK REGISTER

What the system explicitly does NOT defend against (accepted, documented):

| # | Risk | Why accepted | Detection |
|---|------|--------------|-----------|
| R-1 | Root/uid-0 rewrites files AND seals | OS-level WORM not implemented; single-user VM | None — trust the machine |
| R-2 | Mint-string forgery (`priority_minted_by='governor'` set by worker code) | No cryptographic mint; convention + review | Code audit |
| R-3 | Direct adapter calls bypass RPM limiter and budget lock | Enforcement in governed path only | Ledger shows ungoverned executions |
| R-4 | Garbage-but-existent dispatch artifact passes completion | Content verification is the verifier's job | Verifier |
| R-5 | Resolvable-but-false evidence_ref | Content verification of evidence is future work | Manual audit |
| R-6 | Legacy pre-chain ledger prefix individually unchained | Genesis anchor commits to bytes, not records | Seal counts |
| R-7 | No signed timestamps | Wall-clock untrusted by design | N/A |
| R-8 | Truncation to shorter valid prefix | Inherent to hash chains | Seal record-counts |
| R-9 | Stale decision executed directly (RT-C10) | Receipt carries no expiry/token | Manual — use governed path |
| R-10 | Provider-side issues (502s, empty responses, quota misreporting) | Outside our control | Telemetry + fallback chain |

**Threat-model coverage:** 8 boundaries modeled, 8 executable attack tests
(`threat_tests.py`), all defenses demonstrated holding. Falsification records
are filed automatically if any attack ever succeeds.
