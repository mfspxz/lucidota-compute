# Burn execution exec-796f0b50efb2

- ts: 2026-10-08T20:57:14Z
- lane: nvidia
- task_id: task-918202ae02fe
- kind: audit_rs (round 11)
- objective: audit indy-reads ai.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c4f185044cc3b327
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21995
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-796f0b50efb2"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-796f0b50efb2.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Type | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| `GenErrorKind` | `pub enum` | Discriminates failure kinds; no data, `Clone`, `PartialEq`, `Eq`. |
| `GenError` | `pub struct` | `fn new(kind: GenErrorKind, msg: impl Into<String>) -> Self` – wraps a kind and a message; `Display` formats `"{kind:?}: {msg}"`. |
| `Backend` | `pub trait` | `fn name(&self) -> &str` – static identifier.<br>`fn probe(&self) -> ProviderOutcome` – cheap, network‑free health check.<br>`fn generate<'a>(&self, utterance: &'a str, epistemic_hint: &'a str, system_prompt: &'a str) -> Pin<Box<dyn Future<Output = Result<AiReply, GenError>> + Send + 'a>>` – produces a JSON‑shaped `AiReply` or a classified `GenError`. |
| `FIXTURE_TURNS` | `static AtomicU64` | Process‑wide turn counter for deterministic fixture mode; only accessed via atomic ops. |
| `INDY_SYSTEM_PROMPT` | `const &str` | Hard‑coded system prompt used as fallback; immutable. |
| `load_persona` | `pub fn load_persona(name: &str) -> String` | Reads `personas/<sanitized_name>.md`; extracts text after `## System prompt` and strips optional fenced code block. On any failure (missing file, missing marker, empty result) returns `INDY_SYSTEM_PROMPT`. Input: raw persona name; Output: full system‑prompt string. Invariant: returned string is never empty. |

---

**EVIDENCE VIOLATIONS**  
*No direct evidence‑recording code appears in the excerpt.* The module only prepares prompts and forwards model output to the governor; it never writes a `PROVEN`/`DISPROVEN`/`UNKNOWN` claim itself. Therefore **no violations** are observable in the provided lines. (If the `Backend::generate` implementation were to embed such claims without governor approval, that would be a violation, but it is not present here.)

---

**PANIC SURFACES**  
No `unwrap`, `expect`, `panic!`, or `unreachable!` occur outside `#[cfg(test)]` in the visible code. All fallbacks use `unwrap_or_else` or `match … Err(_) => …`. Hence **zero panic surfaces**.

---

**TOP 3 RISKS & REMEDIATIONS**  

| # | Risk (consequence) | Line / Context | Smallest deterministic CI check |
|---|--------------------|----------------|---------------------------------|
| 1 | **Incomplete function** – the `load_persona` body ends abruptly (`else { p …`), which will fail to compile if merged. | Near the end of the file (after `else { p`). | Add a compile‑job that runs `cargo check --manifest-path indy-reads/Cargo.toml`. Failure indicates missing code. |
| 2 | **Potential denial‑of‑service via unbounded string growth** – the filter `name.chars().filter(...).take(32)` limits length, but if the environment variable `PERSONAS_DIR` is extremely long, the constructed `path` could exceed OS limits, causing `read_to_string` to fail and fallback silently, hiding misconfiguration. | `let dir = std::env::var("PERSONAS_DIR").unwrap_or_else(|_| "personas".to_string());`<br>`let path = format!("{}/{}.md", dir, safe);
