# Burn execution exec-e19d0f905259

- ts: 2026-10-08T21:08:49Z
- lane: nvidia
- task_id: task-f642883c6582
- kind: audit_rs (round 15)
- objective: audit model.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e12efdf5403ed9bc
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20852
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e19d0f905259"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e19d0f905259.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Type | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| `DIMS` | `pub const [&str; 3]` | Fixed list `["implemented","deployed","proven"]`. |
| `DimState` | `pub enum` | Variants `Unknown|Asserted|Verified|Failed`. |
| `DimState::as_str` | `pub fn(&self) -> &'static str` | Returns uppercase string literal for the variant. |
| `DimState::lower` | `pub fn(&self) -> &'static str` | Returns lowercase string literal for the variant. |
| `Claim` | `pub struct` | Fields: `id:String`, `subject:String`, `text:String`, `dims:BTreeMap<String,DimState>`, `last_verification:BTreeMap<String,Map<String,Value>>`. Invariants: `dims` contains an entry for each `DIMS` (initialized to `Unknown`). |
| `Claim::overall` | `pub fn(&self) -> &'static str` | Returns `"SHIPPED"` if every `DIMS` entry is `Verified`; else `"BROKEN"` if any entry is `Failed`; else `"NOT SHIPPED"`. No state mutation. |
| `fold` | `pub fn(&[Map<String,Value>]) -> Result<BTreeMap<String,String>,String>` | Processes ledger entries in order, building a map `id → Claim`. Enforces: (I4) no orphan evidence, (I5) claim identity append‑once, valid dimensions, and the state path `Unknown → Asserted → (Verified|Failed)`. Returns `Err` with line‑numbered message on any violation. |
| `str_field` | `fn(&Map<String,Value>,&str,usize) -> Result<String,String>` (private) | Extracts a required string field; returns `Err` with line number if missing or not a string. |

**EVIDENCE VIOLATIONS**  
*No location in the provided code assigns `DimState::Verified` (or `Failed`) without a preceding verification event.*  
- The only assignments to `Verified`/`Failed` occur inside the `"verification"` match arms (lines ~78‑92) after checking `result == "pass"` or `result ∈ {"fail","error","timeout"}`.  
- Therefore, under the current implementation, a claim cannot be recorded as PROVEN/verified without an evidence path.

**PANIC SURFACES**  
*There are no `unwrap`, `expect`, `panic!`, or `unreachable!` calls outside `#[cfg(test)]` in the file.*  
- All fallible operations use `Result` propagation (`ok_or_else`, `?`, or explicit `Err`).  
- Severity: **N/A** (none to fix).

**TOP 3 RISKS**  

| Rank | Finding | Line(s) | Why it’s consequential | Remediation |
|------|---------|---------|------------------------|-------------|
| 1 | `Claim::overall` only evaluates dimensions listed in `DIMS`. Extra dimensions stored in `dims` are ignored, potentially letting a claim report `"SHIPPED"` while an unscheduled dimension is still `Unknown`/`Failed`. | 55‑66 (the `overall` method) | Misrepresents readiness; violates the intent that *all* claimed work must be verified. | Change `overall` to iterate over `self.dims.values()` (or ensure `dims` never contains keys outside `DIMS` by validating on insertion). |
| 2 | Duplicate `assertion` for the same dimension is silently ignored (no error) when the dimension is already `Asserted`. This can mask replay
