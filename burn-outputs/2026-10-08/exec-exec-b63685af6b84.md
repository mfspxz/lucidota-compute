# Burn execution exec-b63685af6b84

- ts: 2026-10-08T20:47:45Z
- lane: nvidia
- task_id: task-249e41fdaed5
- kind: audit_rs (round 8)
- objective: audit indy-reads governor.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: be3df6adc4cdda4b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 36996
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b63685af6b84"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b63685af6b84.txt

## Output excerpt

**Internal reasoning (≤300 tokens)**  
Scanned the visible source for public items, evidence‑related usage, panic calls, and risk patterns. No `unwrap`/`expect`/`panic!`/`unreachable!` appear. Evidence‑setting logic lives in the omitted `decide`/`classify_intent` functions, so we flag that as a potential violation. Authority stripping is done in `AiProposal::sanitize`; the only remaining authority check is the hard‑coded string matcher in `claims_authority`. Normalisation covers zero‑width, homoglyphs, and full‑width ASCII but does not handle other confusable scripts (Greek, Armenian) or leet beyond the limited map. Governor stores receipts and a last hash in `Arc<Mutex>` but provides no methods to append or verify the hash chain, leaving receipt integrity to callers.

---

### 1. PUBLIC API TABLE  

| Item | Type | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| `AiProposal` | `pub struct` | Holds LLM proposal; fields `intent`, `claim`, `hypothesis`, `requested_action`, `response_style` plus authority‑bearing fields (`authority`, `verified`, `execute`, `claim_status`) that **must** be stripped before any trust. |
| `AiProposal::sanitize` | `pub fn sanitize(self) -> (Self, Vec<String>)` | Returns a copy with all authority‑bearing fields set to `None` and a list of rejected field names. Invariant: returned struct never contains non‑`None` authority fields. |
| `GovernorDecision` | `pub struct` | Immutable record of a governor verdict: `decision_id`, `claim_id`, `claim_text`, `allowed`, `reason`, `epistemic_status`, `response_mode`, `rejected_fields`, and a `Receipt` that chains to prior state. |
| `Governor` | `pub struct` | Holds `receipts: Arc<Mutex<Vec<Receipt>>>` and `last_hash: Arc<Mutex<String>>`. Invariant: the vector’s last element’s hash equals the string guarded by `last_hash` (if the invariant is enforced elsewhere). |
| `claims_authority` | `pub fn claims_authority(text: &str) -> bool` | Normalises `text` (zero‑width, homoglyph, case‑fold) and returns `true` iff any of the hard‑coded authority phrases appear. No side‑effects; deterministic. |
| `normalize_for_match` | `fn normalize_for_match(s: &str) -> String` *(not public)* | Internal helper used by `claims_authority`. Starts with stripping zero‑width/BOM/etc., collapses whitespace, lower‑cases, maps full‑width ASCII and a handful of Cyrillic homoglyphs to Latin. |
| `deleet` | `fn deleet(c: char) -> char` *(not public)* | Maps leet digits/symbols (`0→o`, `1→l`, `3→e`, `4→a`, `5→s`, `7→t`, `8→b`, `@→a`, `$→s`) to letters; identity otherwise. |

*(Only items marked `pub` are considered public API.)*

---

### 2. EVIDENCE VIOLATIONS  

No explicit evidence‑checking code appears in the visible fragment. The only place where a claim’s epistemic status could be set to `PROVEN`/`VERIFIED` is inside the omitted `decide`/`classify_intent` logic that populates `GovernorDecision::epistemic_status`. If that code assigns `EpistemicStatus::Pr
