# Burn execution exec-7f15f6c8f27f

- ts: 2026-10-08T20:47:47Z
- lane: nvidia
- task_id: task-23ced30fb912
- kind: audit_rs (round 8)
- objective: audit indy-reads domain.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a8ad29084c824e7e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28057
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7f15f6c8f27f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7f15f6c8f27f.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Kind | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| `Claim::new` | `pub fn` | `text: impl Into<String>, provenance: ProvenanceSource → Claim` – generates a fresh UUID‑v4 `id`, sets `status = Unknown`, `evidence_ids = []`. |
| `assess_claim` | `pub fn` | `&Claim, &[Evidence], &EvidencePolicy → EpistemicStatus` – deterministic oracle: returns `Proven` iff verified supporting evidence ≥ `proven_threshold` **and** > verified contradictory evidence; returns `Disproven` iff verified contradictory evidence ≥ `disproven_threshold` **and** > verified supporting evidence; otherwise `Unknown`. |
| `Session::new` | `pub fn` | `() → Session` – creates a session with a fresh UUID‑v4 `id`, empty `claims`/`evidence` maps, `turns = 0`. |
| `Session::with_id` | `pub fn` | `id: String → Session` – uses caller‑supplied `id` (caller must ensure validity/ uniqueness), otherwise same as `new`. |
| `Claim` | `pub struct` | Holds claim data; invariants: `id` non‑empty, `status` one of `EpistemicStatus`, `evidence_ids` list of strings (not enforced). |
| `Evidence` | `pub struct` | Holds evidence data; invariants: `id` non‑empty, `hash` string, `fixture` true only for demo fixtures. |
| `EvidencePolicy` | `pub struct` | Holds policy; invariants: `proven_threshold`, `disproven_threshold` ≥ 0, `policy_id`/`version` non‑empty. |
| `Session` | `pub struct` | Holds session state; invariants: `id` non‑empty, `turns` non‑decreasing (only incremented by caller). |
| `EpistemicStatus`, `ProvenanceSource`, `EvidenceKind`, `EvidenceStatus` | `pub enum` | Simple discriminated unions; no additional invariants. |

---

**EVIDENCE VIOLATIONS**  
No location in the provided file records a claim as `PROVEN`/`Verified` without an explicit evidence path.  
- `Claim::new` always initializes `status = Unknown`.  
- The only function that can change a claim’s epistemic status is `assess_claim`, which derives its result solely from the supplied `&[Evidence]` slice.  
**Result:** *None*.

---

**PANIC SURFACES**  
The file contains no `unwrap`, `expect`, `panic!`, or `unreachable!` outside `#[cfg(test)]`.  
**Result:** *None*.

---

**TOP 3 RISKS & REMEDIATIONS**

| # | Risk (line‑reference) | Why it matters | Concrete remediation |
|---|-----------------------|----------------|----------------------|
| 1 | **Unused `evidence_ids` in `Claim`** (line ~28) | The field exists but is never populated or consulted, creating a silent divergence between the claim’s recorded evidence and the actual evidence used by `assess_claim`. This can lead to audit trails that do not reflect the true evidential basis. | Add a method `fn add_evidence(&mut self, ev_id: impl Into<String>) { self.evidence_ids.push(ev_id.into()); }` and update `assess_claim` (or a wrapper) to assert that every `Evidence` counted appears in the claim’s `evidence_ids`. Provide a CI unit test that fails if a claim’s `evidence_ids` does not contain all 
