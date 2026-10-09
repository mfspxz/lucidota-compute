# Burn execution exec-c4346fea8a18

- ts: 2026-10-08T20:37:58Z
- lane: nvidia
- task_id: task-7e749cf155b6
- kind: audit_rs (round 5)
- objective: audit indy-reads mcp.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: aad18674a12e13df
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25315
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c4346fea8a18"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c4346fea8a18.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Type | Contract (inputs → outputs) | Invariants / Notes |
|------|------|-----------------------------|--------------------|
| `McpState` | `pub struct` | Holds: `claims: HashMap<String, Claim>`, `evidence: HashMap<String, Evidence>`, `claim_evidence: HashMap<String, Vec<String>>`, `receipts: Vec<Receipt>`, `policy: EvidencePolicy`, `session_id: String`. No public mutators; all mutation happens via private methods (`commit`, `receipt`). | Fields are private; external code can only inspect state through tools that use these fields. |
| `tool_descriptors` | `pub fn () -> Value` | `()` → `Value` (JSON array of MCP tool descriptors). Each descriptor contains `name`, `description`, `inputSchema` with `type: "object"`, `properties` (required string fields) and `required` array. | No forbidden keys appear in schemas; descriptors are static and deterministic. |

**EVIDENCE VIOLATIONS**  
*None found.* The file contains no direct writes to a claim’s epistemic state or verification flag; all state changes would flow through the governor or domain functions (`assess_claim`) which require evidence paths.

**PANIC SURFACES**  
*None found.* All uses of `unwrap` are either `unwrap_or_default` or appear inside `Result` handling (`get_str`). No `panic!`, `expect`, `assert!`, or `unreachable!`
