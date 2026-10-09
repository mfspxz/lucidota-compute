# Burn execution exec-295b2ce53350

- ts: 2026-10-08T21:05:01Z
- lane: nvidia
- task_id: task-6b228706da59
- kind: audit_rs (round 14)
- objective: audit envelope.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e328fd8049b5e8b9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24211
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-295b2ce53350"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-295b2ce53350.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Type | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| `ENV_VERSION` | `pub const &str` | Envelope version string; verifiers must reject any other value. |
| `GENESIS` | `pub const &str` | Special `prev_hash` value for the first envelope. |
| `STATUSES` | `pub const [&str; 3]` | Allowed values for the `status` field (`claimed`, `established`, `authorized`). |
| `SIG_ALG` | `pub const &str` | Fixed signature algorithm tag (`HS256`). |
| `sig_key_path` | `pub fn() -> PathBuf` | Returns the path to the authority key: `$PL_SIG_KEY` if set and non‑empty, otherwise `/home/hatch/workspace/keys/PL_SIG_KEY`. |
| `read_key` | `pub fn() -> Result<[u8;32], String>` | Reads the key file, trims whitespace, validates 64‑hex‑char string, returns the 32‑byte key; on any error returns a generic message **without** leaking the key. |
| `hmac_sha256` | `pub fn(key: &[u8], msg: &[u8]) -> [u8;32]` | Computes RFC 2104 HMAC‑SHA256 over `msg` using `key` (the primitive is the audited `sha2` crate). |
| `ct_eq` | `pub fn(a: &[u8], b: &[u8]) -> bool` | Constant‑time equality test; returns `true` iff slices are identical length and content. |
| `hex` | `pub fn(b: &[u8]) -> String` | Returns lower‑case hexadecimal encoding of `b`. |
| `unhex` | `pub fn(s: &str) -> Result<Vec<u8>, String>` | Decodes a hex string; returns `Err` on odd length or non‑hex characters. |
| `sign_bytes` | `pub fn(key: &[u8], canonical_nosig: &str) -> String` | Returns `"HS256:<hex>"` where `<hex>` is the HMAC‑SHA256 of `canonical_nosig` under `key`. |
| `verify_sig_str` | `pub fn(key: &[u8], sig: &str, canonical_nosig: &str) -> Result<(), String>` | Parses `sig` as `ALG:hex`, checks `ALG == SIG_ALG`, verifies the HMAC matches `canonical_nosig`; returns `Ok(())` on success, descriptive `Err` on any failure. |
| `sig_input` | `pub fn(env: &Map<String, Value>) -> Result<String, String>` *(incomplete in snippet)* | Produces the canonical JSON string of `env` with the `seal` and `sig` fields removed (the data over which the signature is computed). |

---

**EVIDENCE VIOLATIONS** (places where a receipt could be accepted as PROVEN without verifying required evidence)

| Location (line) | Missing evidence check | Why it violates the envelope model |
|-----------------|------------------------|------------------------------------|
| After `sig_input` (not shown) – the verifier likely calls `verify_sig_str` **only**. | No verification that `payload_hash` equals `sha256(canonical_json(payload))`. | Allows a tampered payload to be accepted if the signature is still valid (the signature does not cover the payload hash). |
| Same verifier – no check of `prev_hash`. | No verification that `prev_hash` equals the `seal` of the previous envelope (or `GENESIS` for the first). | Breaks the chain; an attacker could replay or fabricate history. |
| Same verifier – no check of `seal`. | No verification that `seal` equals `sha256(canoni
