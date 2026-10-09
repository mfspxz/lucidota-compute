# Burn execution exec-2b2ff230e5df

- ts: 2026-10-08T20:21:50Z
- lane: nvidia
- task_id: task-11902745bd60
- kind: audit_rs (round 0)
- objective: audit indy-reads mcp.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 79f40ebfc9cbaa23
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25740
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2b2ff230e5df"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2b2ff230e5df.txt

## Output excerpt

**PUBLIC API TABLE**

| Item | Type | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| `McpState` | `pub struct` | Holds mutable collections of claims, evidence, claim‑evidence links, receipts, an `EvidencePolicy`, and a session ID. All fields start empty/default; `session_id` is a fresh UUIDv4 string. |
| `McpState::new` | `pub fn` → `McpState` | No inputs. Returns a fresh state with empty maps/vecs, default policy, and a new UUID session ID. |
| `Default::default for McpState` | `impl Default` | No inputs. Returns `McpState::new()`. |
| `tool_descriptors` | `pub fn` → `serde_json::Value` | No inputs. Returns a JSON array describing the 12 MCP tools; each descriptor includes `name`, `description`, and an `inputSchema` object whose `required` list matches the tool’s mandatory string fields. Allows additional unspecified properties (open‑ended). |

---

**EVIDENCE VIOLATIONS**  
*No location in the provided snippet sets a claim’s status to `PROVEN`/`verified` without first requiring an evidence path.* The only claim‑related functions shown (`claim_evidence` helper, stub tools) either read evidence or defer to the governor; none directly write a verified claim state. Therefore **0 violations** are found in the visible code.

---

**PANIC SURFACES**  
*No `unwrap`, `expect`, `panic!`, or `unreachable!` appear outside `#[cfg(test)]` in the supplied fragment.* All uses are either `.unwrap_or_default()` (safe) or fallible conversions handled via `Result`. Hence **0 panic surfaces**.

---

**TOP 3 RISKS & REMEDIATIONS**

| # | Risk (why consequential) | Concrete remediation |
|---|--------------------------|----------------------|
| 1 | **Forbidden‑key stripping bypass** – `strip_forbidden` only mutates `args` when it is a JSON object. If a caller sends a non‑object value (e.g., a string or number), the forbidden keys are not removed, allowing fields like `"authority"` or `"verified"` to influence downstream logic. | Change `strip_forbidden` to first ensure `args` is an object; if not, return an error (or treat as empty object) and reject the call. Example: `if !args.is_object() { return Err("input must be a JSON object"); }` before iterating. |
| 2 | **Unvalidated tool input length / DoS** – Tools such as `claim.create` require only a `"text"` field with no size limits. A malicious client could send arbitrarily large payloads, exhausting memory or CPU when the text is processed (e.g., hashing, receipt creation). | Add a configurable maximum length (e.g., 10 KB) in `get_str` or a dedicated validator, returning an error if exceeded. Apply the same limit to all string inputs across tools. |
| 3 | **Open‑ended inputSchema permits unknown fields** – The descriptor’s `inputSchema` accepts any additional properties (`"additionalProperties": true` implicitly). This can cause silent acceptance of misspelled or malicious fields, making API contracts unclear and complicating future versioning. | Explicitly set
