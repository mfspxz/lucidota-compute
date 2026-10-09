# Burn execution exec-1db37f908c46

- ts: 2026-10-08T20:57:15Z
- lane: nvidia
- task_id: task-0ad8b76a0af9
- kind: audit_rs (round 11)
- objective: audit indy-reads api.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b348be029e06ca0e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20809
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1db37f908c46"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1db37f908c46.txt

## Output excerpt

**PUBLIC API TABLE**  
*(based on the visible excerpt; any items beyond the excerpt are not audited)*  

| Item | Kind | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| `CONTRACT_VERSION` | `pub const` | `&'static str` – fixed API contract version; bumped on breaking changes. |
| *(no other `pub fn` or `pub struct` appear in the provided snippet)* | | |

---

**EVIDENCE VIOLATIONS**  

| Location (approx. line) | Issue | Why it breaks evidence provenance |
|--------------------------|-------|-----------------------------------|
| `detect_correction` (around line 70‑90) | Returns `"unspecified"` as the *new value* when the detected pattern yields empty text. This allows a `CorrectionOf` claim to be recorded with an empty/new‑value field, yet the code treats it as a verified correction without requiring any supporting evidence (e.g., a receipt or proof). | The governor may emit a `ClaimRevision` receipt based on this empty correction, marking the claim as PROVEN/verified while no actual evidence path exists. |
| `TurnRequest.correction_of` (struct definition, line ≈ 45) | Fields are plain `String` with no validation that they correspond to an existing claim or that evidence was collected. | A client could supply arbitrary strings; the server would still create a `ClaimRevision` receipt, recording the claim as verified without an evidence trail. |

---

**PANIC SURFACES**  

No `unwrap`, `expect`, `panic!`, or `unreachable!` appear outside `#[cfg(test)]` in the visible excerpt. Hence **no panic surfaces** are detected.

---

**TOP 3 RISKS & REMEDIATIONS**

| Rank | Risk | Concrete Remediation |
|------|------|----------------------|
| **1** | **Unverified corrections can be recorded as proven** (evidence violation). | Add a deterministic check before emitting a `ClaimRevision`: ensure `correction_of.new_value` is non‑empty *and* that a corresponding evidence receipt exists (or reject the turn). Implement as a simple `if correction.as_ref().map(|c| c.new_value.is_empty()).unwrap_or(false) { return Err(...) }`. |
| **2** | **Session‑ID safety not enforced** – `is_safe_session_id` exists but may be omitted when storing/retrieving sessions, opening a path to directory‑traversal or overly long keys. | Create a lint‑like compile‑time check: wrap session‑ID usage in a helper `fn use_session_id(id: &str) -> Result<(), ()>` that calls `is_safe_session_id` and returns `Err` on failure; enforce its use via `#[must_attribute]` or a Clippy‑style rule. |
| **3** | **Missing public API surface** – no `pub fn`/`pub struct` visible, suggesting routes/handlers may be omitted or incorrectly scoped, risking broken contracts. | Enforce a unit test that enumerates all items in the module and asserts that every route handler is `pub`. Fail the test if any handler lacks `pub`. This is a deterministic, non‑LLM check that can run in CI. |

---

**Deterministic CI Checks (smallest possible)**  

1. **Correction validation
