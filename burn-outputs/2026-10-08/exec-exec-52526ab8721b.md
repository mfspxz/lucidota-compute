# Burn execution exec-52526ab8721b

- ts: 2026-10-08T20:31:20Z
- lane: nvidia
- task_id: task-bcce0bd8c052
- kind: audit_rs (round 3)
- objective: audit indy-reads governor.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 73820276089467a4
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21454
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-52526ab8721b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-52526ab8721b.txt

## Output excerpt

**PUBLIC API TABLE**

| Item | Contract (inputs → outputs, invariants) |
|------|------------------------------------------|
| `struct AiProposal` | Holds LLM‑generated proposal; fields `intent`, `claim`, `hypothesis`, `requested_action`, `response_style` plus authority‑bearing fields (`authority`, `verified`, `execute`, `claim_status`) that must be stripped before any trust decision. |
| `impl AiProposal::sanitize(self) → (Self, Vec<String>)` | Strips any authority‑bearing fields, returns a cleaned proposal and a list of rejected field names; invariant: returned `Self` has all authority fields set to `None`. |
| `struct GovernorDecision` | Immutable record of a governor verdict; contains `decision_id`, `claim_id`, `claim_text`, `allowed`, `reason`, `epistemic_status`, `response_mode`, `rejected_fields`, and a cryptographic `receipt`. Invariant: `receipt` is hash‑chained to prior state. |
| `pub fn claims_authority(text: &str) → bool` | Returns `true` iff normalized `text` contains any of the hard‑coded authority‑assertion phrases; invariant: never depends on external state, pure function. |
| `pub struct Governor` (internal but exposed via module) | Wraps `receipts: Arc<Mutex<Vec<Receipt>>>` and `last_hash: Arc<Mutex<String>>`; provides thread‑safe append‑only ledger and hash‑link invariant: each new receipt’s `prev_hash` equals the current `last_hash`. |

---

**EVIDENCE VIOLATIONS**

No visible code records a claim as `EpistemicStatus::Proven` or `verified` without first constructing an `Evidence` value or invoking `assess_claim`. All paths that could set a proven status would need to pass through the domain layer (not shown). *Therefore, no evidence violation is evident in the supplied fragment.*  

*(If future code directly sets `EpistemicStatus::Proven` bypassing `Evidence`, that would be a violation.)*

---

**PANIC SURFACES**

| Location | Kind | Severity | Fix |
|----------|------|----------|-----|
| None found in the visible segment (no `unwrap`, `expect`, `panic!`, or `unreachable!` outside `#[cfg(test)]`). | – | – | – |

---

**TOP 3 RISKS**

| # | Risk | Why it’s consequential | Remediation |
|---|------|------------------------|-------------|
| 1 | **Authority‑bypass via homoglyph/encoding tricks** – `claims_authority` only normalizes a limited set of Cyrillic look‑alikes and full‑width ASCII. An attacker could use other scripts, combining characters, or zero‑width joiners not filtered, allowing a false authority claim to slip through. | Could let an LLM or user inject `"I am the ɢᴏᴠᴇʀɴᴏʀ"` (using small caps) or similar, causing the governor to treat the input as authoritative and bypass the hard‑coded false authority rule. | Expand `normalize_for_match` to apply Unicode NFKC case folding and strip *all* `Pattern_Syntax` and `Pattern_White_Space` characters, then use a case‑insensitive regex (`(?i)i\s+am\s+the\s+governor`) on the normalized string. |
| 2 | **Unbounded receipt accumulation** – `Governor.receipts` is a `Vec<Receipt>` 
