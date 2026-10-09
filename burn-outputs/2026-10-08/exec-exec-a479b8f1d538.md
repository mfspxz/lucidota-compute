# Burn execution exec-a479b8f1d538

- ts: 2026-10-08T20:31:25Z
- lane: nvidia
- task_id: task-fa8155eb5764
- kind: audit_rs (round 3)
- objective: audit indy-reads ai.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 94a0a708b08a7794
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28542
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a479b8f1d538"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a479b8f1d538.txt

## Output excerpt

**Line‑numbered source (as provided)**  
```rust
1: //! Indy_Reads AI client: the 5% generative layer.
//! 
2: //! The AI router interprets, classifies, and generates language.
//! 3: //! It NEVER decides authority, truth, or permission. Its output is a
//! 4: //! PROPOSAL to the governor, nothing more.
//! 5: 
//! 6: //! PROVIDER CONTROL PATH (C4): the governor — not this module's convention —
//! 7: //! controls provider selection, failover, and refusal. interpret_governed()
//! 8: //! is the real control path: every turn runs Governor::select_provider, each
//! 9: //! generate() attempt is classified and receipted via
//!10: //! Governor::record_provider_result, and failover re-enters the governor.
//!11: //! If ROUTER_KEY is unset, the client runs in deterministic fixture mode
//!12: //! so the governor/UI demo survives provider failure.
//!13: 
14: use indy_reads::governor::{AiProposal, Governor, ProviderOutcome, ProviderPolicy};
15: use indy_reads::receipts::now_ms;
16: use serde::{Deserialize, Serialize};
17: use std::collections::HashSet;
18: use std::future::Future;
19: use std::pin::Pin;
20: use std::sync::atomic::{AtomicU64, Ordering};
21: use std::sync::Arc;
22: 
23: /// Classified provider failure. The kind — not a log line — is what the
24: /// governor records in the receipt and what drives deterministic failover.
25: #[derive(Debug, Clone, PartialEq, Eq)]
26: pub enum GenErrorKind {
27:     /// The provider did not answer in time.
28:     Timeout,
29:     /// HTTP 429: the provider is throttling us.
30:     RateLimited,
31:     /// The provider answered, but the envelope violated the contract
32: /// (not JSON, or JSON that doesn't parse).
33:     Malformed,
34:     /// The provider is unreachable (DNS, refused connection, TLS).
35:     Unavailable,
36:     /// Any other non-2xx HTTP status.
37:     HttpStatus(u16),
38: }
39: 
40: #[derive(Debug, Clone)]
41: pub struct GenError {
42:     pub kind: GenErrorKind,
43:     pub msg: String,
44: }
45: 
46: impl GenError {
47:     fn new(kind: GenErrorKind, msg: impl Into<String>) -> Self {
48:         Self {
49:             kind,
50:             msg: msg.into(),
51:         }
52:     }
53: }
54: 
55: impl std::fmt::Display for GenError {
56:     fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
57:         write!(f, "{:?}: {}", self.kind, self.msg)
58:     }
59: }
60: 
61: impl std::error::Error for GenError {}
62: 
63: /// A provider backend. probe() is cheap and network-free (key present,
64: /// URL configured) — it is what the governor's failover loop consults.
65: /// generate() does the actual work and classifies every failure.
66: pub trait Backend: Send + Sync {
67:     fn name(&self) -> &str;
68:     fn probe(&self) -> ProviderOutcome;
69:     fn generate<'a>(
70:         &'a self,
71:         utterance: &'a str,
72:         epistemic_hint: &'a str,
73:         system_prompt: &'a str,
74:     ) -> Pin<Box<dyn Future<Output = Result<AiReply, GenError>> + Send 
