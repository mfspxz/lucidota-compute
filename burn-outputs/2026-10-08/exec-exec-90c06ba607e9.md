# Burn execution exec-90c06ba607e9

- ts: 2026-10-08T20:43:36Z
- lane: nvidia
- task_id: task-334e4ea0734e
- kind: audit_rs (round 7)
- objective: audit context.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3a71004514f0bc3c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 29213
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-90c06ba607e9"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-90c06ba607e9.txt

## Output excerpt

**PUBLIC API TABLE**

| Symbol | Type | Contract (inputs → outputs) & invariants |
|--------|------|------------------------------------------|
| `pub struct Receipt` | struct | `body: String` – deterministic receipt text.<br>`hash: String` – SHA‑256 hex of `body`.<br>**Invariant:** `hash == sha_hex(&body)`. |
| `pub fn build(project: &str) -> Result<Receipt, StoreError>` | function | Takes a project name, reads all canon kinds, verifies chains, composes a deterministic body (constitution, contracts, decisions, supersessions, violations, next‑action, repo binding) and returns `Receipt { body, hash }`.<br>**Invariant:** returned `hash` equals `sha_hex(&body)`. |

---

**EVIDENCE VIOLATIONS**  
*(places where a claim could be recorded as **PROVEN**/verified without an evidence path)*  

- **`pl_state()`** (≈ line 58) returns raw rows from the PL binary.  
- In `build()` the rows are used only to detect `"failed"` dimensions (≈ line 115) and to compute the *next action* (≈ lines 124‑134).  
- **No check** is performed that a PL row marked `"proven"` or `"shipped"` is backed by an evidence artifact (e.g., an evidence hash stored in the ledger).  
- Consequently, a claim could be treated as PROVEN/shipped **solely** because the PL binary reports it, violating the evidence‑requirement (C5).

*Cited lines (approx.):*  
- `let pl = pl_state();` – line 112  
- `if r[dim] == "failed" { … }` – line 115  
- `match rows.iter().find(|r| r["overall"] != "shipped") { … }` – line 124  

---

**PANIC SURFACES**  
*(unwrap / expect / panic! / unreachable! outside `#[cfg(test)]`)*  

| Location | Severity | One‑line fix |
|----------|----------|--------------|
| `let sup = &all["supersessions"];` (≈ line 84) – indexing a `BTreeMap`; will panic if the key `"supersessions"` is missing from `all`. | Low | Replace with `let sup = all.get("supersessions").ok_or(StoreError::MissingKind("supersessions"))?;` and propagate the error. |
| No other `unwrap`, `expect`, `panic!`, or `unreachable!` appear in the shown code. | — | — |

---

**TOP 3 RISKS**

| # | Risk | Why it’s consequential | Concrete remediation |
|---|------|-----------------------|----------------------|
| 1 | **Missing evidence verification for PL proven/shipped status** (see Evidence Violations). | Allows a claim to be marked PROVEN without any verifiable evidence, breaking the proof‑ledger’s trust model. | Extend `pl_state()` to require an `evidence_hash` field (or similar) and verify that hash against an entry in the store; treat missing/invalid evidence as `"failed"` or return `None`. |
| 2 | **Potential panic on missing `supersessions` key** (see Panic Surfaces). | A malformed store (e.g., a new kind added to `KINDS` but not yet persisted) would crash the receipt builder, causing denial‑of‑service. | Use `.get()` with error handling as shown above; return a descriptive `StoreError`. |
| 3. | **Dependence on external PL binary for determinism**. The receipt is claimed to be byte‑identical for identical C
