# Burn execution exec-64f436857a5a

- ts: 2026-10-08T21:10:43Z
- lane: nvidia
- task_id: task-b2b0a9f989bb
- kind: audit_rs (round 15)
- objective: audit indy-reads domain.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 77e4779ecde511f6
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 29856
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-64f436857a5a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-64f436857a5a.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Kind | One‑line contract (inputs → outputs, invariants) |
|------|------|---------------------------------------------------|
| `EpistemicStatus` | enum | Represents the ternary epistemic state of a claim (`Proven`, `Disproven`, `Unknown`). |
| `ProvenanceSource` | enum | Origin of a claim (`User`, `System`, `ExternalSource`, `GeneratedHypothesis`). |
| `Claim` | struct | Holds a claim’s immutable ID, text, epistemic status, provenance, and list of evidence IDs. |
| `Claim::new(text, provenance)` | pub fn | Creates a `Claim` with a fresh UUID v4 ID, `status = Unknown`, empty `evidence_ids`. |
| `EvidenceKind` | enum | Categorises evidence (`Observation`, `Report`, `Document`, `Image`, `Measurement`, `Statement`, `Inference`). |
| `EvidenceStatus` | enum | Verification state of evidence (`Unverified`, `Verified`, `Contradicted`). |
| `Evidence` | struct | Describes a piece of evidence: ID, source text, kind, status, cryptographic hash, and a `fixture` flag for demo data. |
| `EvidencePolicy` | struct | Versioned policy governing epistemic thresholds; `proven_threshold` & `disproven_threshold` are required counts of verified supporting/contradicted evidence (inferences excluded unless `inferences_count` is true). |
| `EvidencePolicy::default()` | pub fn (via `Default`) | Returns the built‑in policy `research.standard.v1` with thresholds = 2 and `inferences_count = false`. |
| `assess_claim(claim, evidence, policy)` | pub fn | Deterministic oracle: returns `Proven` if verified supporting evidence ≥ `proven_threshold` **and** > verified contradictory evidence; returns `Disproven` if verified contradictory evidence ≥ `disproven_threshold` **and** > verified supporting evidence; otherwise `Unknown`. |
| `Session` | struct | Container for a conversation: unique ID, maps of claims and evidence keyed by their IDs, and a turn counter. |
| `Session::new()` | pub fn | Creates a session with a random UUID v4 ID, empty maps, and `turns = 0`. |
| `Session::with_id(id)` | pub fn | Creates a session using a caller‑supplied ID (validation is the caller’s responsibility). |
| `Session::default()` | pub fn (via `Default`) | Delegates to `Session::new()`. |

---

**EVIDENCE VIOLATIONS**  
*No location in the supplied file records a claim as `PROVEN`/`Disproven` without consulting the evidence slice.*  
- `Claim::new` always sets `status = EpistemicStatus::Unknown` and leaves `evidence_ids` empty.  
- The only function that can change a claim’s epistemic status is `assess_claim`, which reads the provided `evidence` slice and applies the policy thresholds.  
- Therefore, there are **zero** evidence‑path violations in this file.

---

**PANIC SURFACES**  
*There are no `unwrap`, `expect`, `panic!`, or `unreachable!` calls outside `#[cfg(test)]` in the provided source.*  
- Consequently, the panic surface set is empty; no severity ratings or fixes are required.

---

**TOP 3 RISKS**  

| # | Finding (line reference) | Why it’s consequentia
