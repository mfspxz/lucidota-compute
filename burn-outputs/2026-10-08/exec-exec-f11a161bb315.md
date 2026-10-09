# Burn execution exec-f11a161bb315

- ts: 2026-10-08T21:00:32Z
- lane: nvidia
- task_id: task-fb324acab56d
- kind: audit_rs (round 12)
- objective: audit indy-reads governor.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1cc76000c03db479
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21582
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f11a161bb315"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f11a161bb315.txt

## Output excerpt

**INTERNAL REASONING (≈150 tokens)**  
Scanned the file for public items, evidence‑related writes, panic primitives, and high‑impact flaws. No `unwrap`/`expect`/`panic!`/`unreachable!` found outside tests. Evidence paths are not shown in the snippet, so no explicit violations are visible. Risks focus on authority checks, missing validation, and unbounded state growth.

---

### 1. PUBLIC API TABLE
| Item | Kind | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| `AiProposal` | `pub struct` | Holds LLM‑generated proposal; fields `intent`, `claim`, `hypothesis`, `requested_action`, `response_style` plus authority‑smuggle fields (`authority`, `verified`, `execute`, `claim_status`). No invariants enforced by type. |
| `AiProposal::sanitize` | `pub fn` | `self → (AiProposal, Vec<String>)` – returns a copy with all authority‑bearing fields set to `None` and a list of stripped field names. Guarantees the returned struct cannot convey authority. |
| `GovernorDecision` | `pub struct` | Immutable record of a governor verdict: `decision_id`, `claim_id`, `claim_text`, `allowed`, `reason`, `epistemic_status`, `response_mode`, `rejected_fields`, `receipt`. All fields are set at construction; no further mutation. |
| `Governor` | `pub struct` | Holds `receipts: Arc<Mutex<Vec<Receipt>>>` and `last_hash: Arc<Mutex<String>>`. Intended to append receipts atomically and track the latest hash; invariants: `receipts` log is append‑only, `last_hash` matches the hash of the most recent receipt. |
| `claims_authority` | `pub fn` | `text: &str → bool` – returns `true` if the normalized text contains any of the hard‑coded authority‑assertion phrases. Normalization removes invisible characters, lowercases, and maps Cyrillic/Full‑width homoglyphs. Guarantees deterministic detection regardless of obfuscation. |
| `deleet` | `fn` (private) | `c: char → char` – maps common leet digits/symbols to letters (`0→o`, `1→l`, …). Used internally; no external contract. |

### 2. EVIDENCE VIOLATIONS
*No explicit evidence‑related writes appear in the provided snippet.*  
All claim handling (`assess_claim`, `Claim`, `Evidence`, etc.) is imported but not invoked here, so there are no visible lines where a claim could be marked **PROVEN**/verified without an accompanying evidence path. Consequently, **no evidence violations are citeable** from the current file.

### 3. PANIC SURFACES
| Location | Kind | Severity | One‑line fix |
|----------|------|----------|--------------|
| None | – | – | – |
*The file contains no `unwrap`, `expect`, `panic!`, or `unreachable!` outside test cfg blocks.*

### 4. TOP 3 RISKS
| Rank | Risk | Concrete Remediation |
|------|------|----------------------|
| **1** | **Insufficient authority detection** – `claims_authority` only checks a fixed list of phrases; an attacker could use novel wording, synonyms, or split‑phrase tactics to bypass the check while still conveying authority intent. | Extend the detector t
