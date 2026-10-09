# Burn execution exec-707abca62380

- ts: 2026-10-08T20:25:00Z
- lane: nvidia
- task_id: task-52012da98abe
- kind: audit_rs (round 1)
- objective: audit indy-reads mcp.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d8fa01ae763f065c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22677
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-707abca62380"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-707abca62380.txt

## Output excerpt

Internal reasoning (≈120 tokens):  
Scan the file for pub items, check for unverified claim state changes, look for unwrap/expect/panic, note safety gaps, then craft three risk claims and an adversarial test targeting the evidence‑free verification assumption.

---

**PUBLIC API TABLE**

| Item | Contract (inputs → outputs, invariants) |
|------|------------------------------------------|
| `pub struct McpState` | Holds mutable maps of `claims`, `evidence`, `claim_evidence`, a `receipts` vector, an `EvidencePolicy`, and a `session_id`. Invariants: all IDs are strings; `receipts` forms a hash‑chained log; `session_id` is a UUID v4 string. |
| `pub fn new() -> McpState` | → `McpState` with empty collections, default policy, fresh UUID session. No inputs; guarantees empty state. |
| `impl Default for McpState` | → `McpState` via `new()`. Same contract as `new()`. |
| `pub fn strip_forbidden(args: &mut Value) -> Vec<String>` | `args` (JSON‑RPC params) mutated in‑place; removes any top‑level keys listed in `FORBIDDEN_KEYS`. Returns list of stripped keys. Invariant: after call, `args` contains none of the forbidden keys. |
| `pub fn tool_descriptors() -> Value` | → JSON array of tool descriptors (name, description, inputSchema). No inputs; each descriptor lists required string fields; schema allows additional properties. Invariant: returned value is valid JSON‑RPC `methods` list. |

*(All other functions (`commit`, `receipt`, `claim_evidence`, RPC helpers, `tool_ok`, `tool_err`, `get_str`) are `fn`‑only and not part of the public API.)*

---

**EVIDENCE VIOLATIONS**  
No location in the provided snippet sets a claim’s status to `PROVEN`/`verified` without an evidence path. The only mutators are `claim.create` (inserts claim with status `UNKNOWN`) and the implied `claim.evaluate` (which derives status from evidence via `assess_claim`). Hence **0 violations** detected.

---

**PANIC SURFACES**  
No `unwrap`, `expect`, `panic!`, or `unreachable!` appear outside `#[cfg(test)]` in the displayed code. All fallible operations use `unwrap_or_default`, `map…unwrap_or_default`, or return `Result`. **0 panic surfaces**.

---

**TOP 3 RISKS**

| # | Risk | Why it’s consequential | Concrete remediation |
|---|------|-----------------------|----------------------|
| 1 | **Forbidden‑key nesting** – `strip_forbidden` only scrubs top‑level keys. A caller could embed forbidden fields inside a nested object (e.g., `{ "text": "...", "extra": { "authority": "high" } }`) and they would survive, potentially influencing authority or epistemic state downstream. | Medium‑high – could subvert the governor’s non‑influence guarantee. | Recursively walk the JSON value and strip any key matching `FORBIDDEN_KEYS` at any depth, or reject inputs containing such keys anywhere. |
| 2 | **Receipt chain genesis handling** – When the receipts vector is empty, `prev` becomes an empty string, then `"GENESIS"` is used, and its hash is stored as `prev_hash`. If the hash of an empty string colli
