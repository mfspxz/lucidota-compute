# Burn execution exec-2df32a0e508a

- ts: 2026-10-08T21:05:38Z
- lane: nvidia
- task_id: task-a2570d173316
- kind: audit_rs (round 14)
- objective: audit model.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 547093aada45b619
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27576
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2df32a0e508a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2df32a0e508a.txt

## Output excerpt

**INTERNAL REASONING (≤300 tokens)**  
The code is straightforward: a fold over ledger entries builds Claim state machines. No `unwrap`/`expect`/`panic!` appear outside tests. The only state transitions are:  
- `assertion`: UNKNOWN → ASSERTED (guarded).  
- `verification`: any state → VERIFIED on “pass” or → FAILED on other results (no guard).  
Evidence (`last_verification`) is stored on every verification call. The main safety gaps are the missing guard that prevents a FAILED dimension from being turned VERIFIED, and the silent no‑op when an assertion is applied to a non‑UNKNOWN dimension.  

---

### 1. PUBLIC API TABLE  

| Item | Contract (inputs → outputs, invariants) |
|------|------------------------------------------|
| `pub const DIMS: [&str; 3]` | – → slice `["implemented","deployed","proven"]`; invariant: list of valid dimension names. |
| `pub enum DimState { Unknown, Asserted, Verified, Failed }` | – → discriminant; invariant: represents one of four lifecycle states. |
| `impl DimState { pub fn as_str(&self) -> &'static str }` | `self` → uppercase string (`"UNKNOWN"` …); invariant: matches enum variant. |
| `impl DimState { pub fn lower(&self) -> &'static str }` | `self` → lowercase string (`"unknown"` …); invariant: matches enum variant. |
| `pub struct Claim { id, subject, text, dims, last_verification }` | – → struct; invariant: `dims` contains exactly the keys in `DIMS`; `last_verification` holds evidence only for dimensions that have been verified/failed. |
| `impl Claim { pub fn overall(&self) -> &'static str }` | `&self` → `"SHIPPED"` if all dims `Verified`; else `"BROKEN"` if any dim `Failed`; else `"NOT SHIPPED"`; invariant: depends only on current `dims`. |
| `pub fn fold(entries: &[Map<String,Value>]) -> Result<BTreeMap<String,Claim>,String>` | slice of ledger JSON objects → map of claims keyed by `id` or error string; enforces: (I4) no orphan evidence, (I5) claim id append‑once, valid dimensions, and UNKNOWN→ASSERTED→VERIFIED|FAILED path. |
| `fn str_field(e: &Map<String,Value>, k: &str, ln: usize) -> Result<String,String>` (private) | map, key, line number → value as `String` or error if missing/not a string; invariant: used only for required fields. |

---

### 2. EVIDENCE VIOLATIONS  

*No location sets a dimension to `Verified` without also storing the verification event in `last_verification`.*  
- The only assignments to `DimState::Verified` occur at **lines 78‑80** (inside the `verification` match arm for `"pass"`).  
- At the same line, **line 83** (`c.last_verification.insert(dim, e.clone());`) records the evidence.  

**Result:** No evidence violation found.

---

### 3. PANIC SURFACES  

| Location | Kind | Severity | Fix (one line) |
|----------|------|----------|----------------|
| *None* | – | – | The code contains no `unwrap`, `expect`, `panic!`, or `unreachable!` outside `#[cfg(test)]`. |

---

### 4. TOP 3 RISKS  

| # | Risk | Line(s) | Why consequential | Deterministic CI check (smallest) |
|---|-----
