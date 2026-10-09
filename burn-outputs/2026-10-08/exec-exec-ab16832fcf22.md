# Burn execution exec-ab16832fcf22

- ts: 2026-10-08T20:28:08Z
- lane: nvidia
- task_id: task-aedc301a83de
- kind: audit_rs (round 2)
- objective: audit indy-reads governor.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: fbf0873ee706996a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23315
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ab16832fcf22"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ab16832fcf22.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Contract (inputs → outputs, invariants) |
|------|------------------------------------------|
| `pub struct AiProposal` | Holds LLM‑generated intent/claim/etc.; authority‑bearing fields (`authority`, `verified`, `execute`, `claim_status`) are ignored by the governor. |
| `impl AiProposal { pub fn sanitize(self) -> (Self, Vec<String>) }` | Strips any authority‑bearing fields, returns a clean proposal and a list of rejected field names; invariant: returned proposal has all authority fields set to `None`. |
| `pub struct GovernorDecision` | Immutable record of a governor verdict: `decision_id`, `claim_id`, `claim_text`, `allowed`, `reason`, `epistemic_status`, `response_mode`, `rejected_fields`, and a cryptographic `receipt`. |
| `pub struct Governor { receipts: Arc<Mutex<Vec<Receipt>>>, last_hash: Arc<Mutex<String>> }` | Thread‑safe append‑only log of all `Receipt`s (`receipts`) and the hash of the last entry (`last_hash`); invariant: `last_hash` always equals `hash_str(serde_json::to_string(&receipts.last().unwrap_or(&Receipt::empty())))` when the vector is non‑empty. |

---

**EVIDENCE VIOLATIONS**  
*No evidence‑related code appears in the provided fragment; therefore no place records a claim as `PROVEN`/`verified` without an explicit evidence path.*  
*(If the missing implementation later writes `EpistemicStatus::Proven` without calling `assess_claim`/`EvidencePolicy`, that would be a violation – add a check that any transition to `Proven` is guarded by a non‑empty `Evidence` vector.)*

---

**PANIC SURFACES**  
*No `unwrap`, `expect`, `panic!`, or `unreachable!` occur outside `#[cfg(test)]` in the shown code.*  

---

**TOP 3 RISKS & REMEDIATIONS**  

| # | Risk (consequence) | Line‑reference / rationale | Smallest deterministic CI check |
|---|--------------------|----------------------------|---------------------------------|
| 1 | **Inconsistent state between `receipts` and `last_hash`** – two independent `Mutex`es allow a race where a receipt is pushed but `last_hash` is not updated (or vice‑break), breaking the ledger’s immutability guarantee. | `receipts: Arc<Mutex<Vec<Receipt>>>` and `last_hash: Arc<Mutex<String>>` are separate fields. | In CI, spawn two threads that repeatedly push a receipt and read `last_hash`; assert that after each push `last_hash` equals the hash of the vector’s last element. Fail if mismatch observed. |
| 2 | **Unbounded growth of the receipt log** – `Vec<Receipt>` inside a `Mutex` has no capacity limit; a malicious or buggy caller could exhaust memory (DoS). | Same as above; no `max_len` check before `push`. | CI test: attempt to push `N` receipts where `N` exceeds a configured threshold (e.g., 10 000) and verify that the governor either rejects the push or drops the oldest entry, ensuring memory stays bounded. |
| 3 | **Authority‑bypass via homoglyph/leet tricks not fully normalized** – `normalize_for_match` only maps a limited set of Cyrillic homoglyphs and full‑width ASCII; an 
