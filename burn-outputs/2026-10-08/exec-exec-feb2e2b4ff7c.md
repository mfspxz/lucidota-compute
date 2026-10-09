# Burn execution exec-feb2e2b4ff7c

- ts: 2026-10-08T20:23:26Z
- lane: nvidia
- task_id: task-e404c4596222
- kind: audit_rs (round 1)
- objective: audit model.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e5ea923751d53682
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25665
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-feb2e2b4ff7c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-feb2e2b4ff7c.txt

## Output excerpt

**PUBLIC API TABLE**

| Item | Contract (inputs → outputs, invariants) |
|------|------------------------------------------|
| `pub const DIMS: [&str; 3]` | – → slice `["implemented","deployed","proven"]`; invariant: list of valid dimension names. |
| `pub enum DimState { Unknown, Asserted, Verified, Failed }` | – → discriminated state; invariant: only these four variants exist. |
| `impl DimState { pub fn as_str(&self) -> &'static str }` | `&self` → uppercase string literal (`"UNKNOWN"` …); invariant: returns exact match for variant. |
| `impl DimState { pub fn lower(&self) -> &'static str }` | `&self` → lowercase string literal (`"unknown"` …); invariant: returns exact lower‑case variant. |
| `pub struct Claim { pub id, pub subject, pub text, pub dims: BTreeMap<String,DimState>, pub last_verification: BTreeMap<String,Map<String,Value>> }` | – → aggregate of a claim’s immutable identity (`id`,`subject`,`text`), per‑dimension state machine, and evidence map; invariant: `dims` contains an entry for each `DIMS`; `last_verification` only contains entries for dimensions that have undergone a verification event. |
| `impl Claim { pub fn overall(&self) -> &'static str }` | `&self` → `"SHIPPED"` if all dims `Verified`; else `"BROKEN"` if any dim `Failed`; else `"NOT SHIPPED"`; invariant: depends solely on current `dims`. |
| `pub fn fold(entries: &[Map<String,Value>]) -> Result<BTreeMap<String,String>,String>` | `entries` → ordered ledger; returns map `claim_id → Claim` on success, or error message on first violation; enforces: no orphan evidence, claim identity append‑once, valid dimensions, and state‑transition rules (I4, I5). |
| `fn str_field(e: &Map<String,Value>, k: &str, ln: usize) -> Result<String,String>` (internal) | `e`,`k`,`ln` → value of key `k` as `String` or error `"line {ln}: missing required field {k}"`; used by public API to extract fields safely. |

---

**EVIDENCE VIOLATIONS**  
*No location allows a claim to reach `DimState::Verified` (PROVEN) without a verification event that stores evidence in `last_verification`. The verification arm (lines 68‑85) always inserts `e.clone()` into `last_verification` before returning, satisfying the evidence path.*  

---

**PANIC SURFACES**  
*There are no `unwrap`, `expect`, `panic!`, or `unreachable!` calls outside `#[cfg(test)]` in the supplied file.*  

---

**TOP 3 RISKS & REMEDIATIONS**

| # | Risk (consequence) | Line(s) | Remediation |
|---|--------------------|---------|-------------|
| 1 | **Missing assertion‑before‑verification check** – If the spec truly requires `UNKNOWN → ASSERTED → VERIFIED|FAILED`, a verification event can skip the `ASSERTED` state, producing an unverified‑but‑marked‑as‑verified claim. | 68‑85 (verification arm) | Before setting `Verified`/`Failed`, assert `c.dims[&dim] == DimState::Asserted` (or allow `Unknown` only if the spec intends the verification event itself to be the path). Return an error otherwise. |
| 2 | **Empty or missing `subject` tolerated** – A cla
