# Burn execution exec-75ea37c12ffb

- ts: 2026-10-08T20:45:24Z
- lane: nvidia
- task_id: task-9ee1091d0b72
- kind: audit_rs (round 8)
- objective: audit envelope.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: bc318a41ddf6526e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23967
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-75ea37c12ffb"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-75ea37c12ffb.txt

## Output excerpt

**PUBLIC API TABLE**  
| Symbol | Type | Contract (inputs → outputs, invariants) |
|--------|------|------------------------------------------|
| `ENV_VERSION` | `pub const &str` | Fixed envelope version string `"lucidota-receipt/1"`; verifiers must reject any other value. |
| `GENESIS` | `pub const &str` | Constant `"GENESIS"` used as `prev_hash` for the first envelope. |
| `STATUSES` | `pub const [&str; 3]` | Allowed status values: `["claimed", "established", "authorized"]`. |
| `SIG_ALG` | `pub const &str` | Signature algorithm tag `"HS256"`; only this alg is accepted. |
| `sig_key_path` | `pub fn() -> std::path::PathBuf` | Returns the path to the authority key: `$PL_SIG_KEY` if set and non‑empty, otherwise `/home/hatch/workspace/keys/PL_SIG_KEY`. No I/O performed. |
| `read_key` | `pub fn() -> Result<[u8;32], String>` | Reads the key file, trims whitespace, validates 64‑hex‑digit string, converts to `[u8;32]`. Returns `Err` if file missing, empty, malformed, or not exactly 64 hex chars. The key bytes are **never** logged or embedded in error messages. |
| `hmac_sha256` | `pub fn(key: &[u8], msg: &[u8]) -> [u8;32]` | Computes RFC 2104 HMAC‑SHA256 over `msg` using `key`. Pure function; no panic. |
| `ct_eq` | `pub fn(a: &[u8], b: &[u8]) -> bool` | Constant‑time equality test; returns `true` iff slices equal length and each byte equal. |
| `hex` | `pub fn(b: &[u8]) -> String` | Lower‑case hex encoding of `b`. |
| `unhex` | `pub fn(s: &str) -> Result<Vec<u8>, String>` | Decodes hex string `s` to `Vec<u8>`; returns `Err` if length odd or non‑hex digit. |
| `sign_bytes` | `pub fn(key: &[u8], canonical_nosig: &str) -> String` | Returns `"HS256:<hex>"` where `<hex>` is HMAC‑SHA256(`key`, `canonical_nosig`). Intended for test injection; `wrap` (not shown) reads the key file. |
| `verify_sig_str` | `pub fn(key: &[u8], sig: &str, canonical_nosig: &str) -> Result<(), String>` | Parses `sig` as `"ALG:hex"`, checks `ALG == SIG_ALG`, decodes hex, recomputes expected MAC via `sign_bytes`, compares with `ct_eq`. Returns `Ok(())` on match, otherwise `Err` with descriptive message. |
| `sig_input` | `pub fn(env: &Map<String, Value>) -> Result<String, String>` | (incomplete in snippet) Should return the canonical JSON of `env` **with** `seal` and `sig` fields removed, ready for signing/verification. |

*No `pub struct`s appear in the supplied fragment.*

---

**EVIDENCE VIOLATIONS**  
A “proven/verified” claim requires that every piece of data influencing the trust decision is cryptographically bound to the authority key. The following spots miss that binding:

| Location (approx. line) | Missing evidence binding |
|--------------------------|--------------------------|
| `verify_sig_str` (after MAC check) – **no verification** that `payload_hash` matches a canonical hash of `payload`. The envelope can be accepted even if `payload_hash` is absent, wrong, or omitted, allowing a forged claim to be marked PROVEN without evidence. |
| `sig_input` (incomplete) – if t
