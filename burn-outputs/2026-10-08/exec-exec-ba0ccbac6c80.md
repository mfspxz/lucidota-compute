# Burn execution exec-ba0ccbac6c80

- ts: 2026-10-08T21:17:03Z
- lane: nvidia
- task_id: task-d9f7bd5c7541
- kind: audit_rs (round 17)
- objective: audit indy-reads ai.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7be191c5802e3329
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 30033
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ba0ccbac6c80"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ba0ccbac6c80.txt

## Output excerpt

**Internal reasoning (≈150 tokens)**  
Scanned the file for public items, evidence‑claim paths, panics, and risks. Found only `load_persona`, `GenErrorKind`, `GenError`, `Backend` trait, and a static counter. No explicit PROVEN recording, no `unwrap/panic!`. Identified three risks related to persona loading, environment‑variable size, and unused fixture counter.

---

### 1. PUBLIC API TABLE
| Item | Type | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| `GenErrorKind` | `pub enum` | Discriminates failure kinds; no data. |
| `GenError` | `pub struct` | `kind: GenErrorKind, msg: String`; carries failure context. |
| `Backend` | `pub trait` | `name() → &str` (static name); `probe() → ProviderOutcome` (cheap, network‑free); `generate(utterance, epistemic_hint, system_prompt) → Pin<Box<dyn Future<Output=Result<AiReply,GenError>>+Send>>` (async language generation, classifies errors). |
| `load_persona` | `pub fn(name: &str) → String` | Reads `personas/<sanitized_name>.md` (or env `PERSONAS_DIR`), extracts text after “## System prompt”, strips optional fenced code block, returns that prompt; on any failure falls back to built‑in `INDY_SYSTEM_PROMPT`. Input must be a UTF‑8 string; output is a valid prompt string. |
| `FIXTURE_TURNS` | `static AtomicU64` (internal) | Process‑wide turn counter for deterministic fixture mode; accessed via atomic ops only. |

*(No other `pub fn`/`pub struct` visible in the excerpt.)*

---

### 2. EVIDENCE VIOLATIONS
**None found.**  
The file contains no code that records a claim as `PROVEN`/`verified` without an explicit evidence path. All logic pertains to prompt loading and error classification.

---

### 3. PANIC SURFACES
**None found.**  
No `unwrap`, `expect`, `panic!`, or `unreachable!` appear outside `#[cfg(test)]` in the provided excerpt.

---

### 4. TOP 3 RISKS & REMEDIATIONS  

| # | Risk (consequence) | Line / Location | Concrete Remediation |
|---|--------------------|-----------------|----------------------|
| 1 | **Unverified persona content** – A custom `<name>.md` file could contain statements presented as fact (e.g., “The claim is PROVEN”) that the AI might echo, violating the “never manufacture evidence” rule. | `load_persona` (lines ~45‑80, where file text is returned) | Add a deterministic CI test that loads a sample persona file and asserts the returned string does **not** contain the substrings `"PROVEN"`, `"DISPROVEN"` (case‑insensitive) unless preceded by an evidence marker (e.g., `"Evidence:"`). |
| 2 | **Environment‑variable DoS** – `PERSONAS_DIR` could be set to an extremely long string, causing excessive allocation when building `format!("{}/{}.md", dir, safe)`. | Line 42: `let dir = std::env::var("PERSONAS_DIR").unwrap_or_else(|_| "personas".to_string());` | Add a CI check that reads the env var, rejects lengths > 255 characters (or a reasonable limit), and substitutes the default. Implement a guard: `let dir = std::env::var("PERSONAS_DIR
