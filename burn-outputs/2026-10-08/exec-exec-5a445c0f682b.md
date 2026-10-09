# Burn execution exec-5a445c0f682b

- ts: 2026-10-08T20:57:44Z
- lane: nvidia
- task_id: task-d96744274b20
- kind: cross_review (round 11)
- objective: cross-file contract agreement: audit.rs vs envelope.rs
- task_class: reasoning value: 0.7
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4a33ebc1a013ddf8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23000
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5a445c0f682b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5a445c0f682b.txt

## Output excerpt

**Mismatch Summary**

| # | File (line) | Aspect | What the code does | What the other side expects | Severity | Who should change |
|---|-------------|--------|--------------------|----------------------------|----------|-------------------|
| 1 | `audit.rs` ≈ L35 (`pub fn integrity …`) | **Error‑handling contract** | Returns `()`; errors are accumulated in a `&mut Report` via `String` messages. | `envelope.rs` public crypto functions (sign/verify) return `Result<…, Error>` (the usual pattern for fallible I/O/crypto). | Medium – callers must adapt to two different error‑propagation styles. | **audit.rs** – change its public validators to return `Result<(), AuditError>` (or at least provide a `Result` wrapper) so the style matches envelope.rs. |
| 2 | `audit.rs` ≈ L45 (`pub fn semantics …`) | Same as #1 – uses `Report` only. | Same mismatch. | Same. | Medium | **audit.rs** – same fix as #1. |
| 3 | `audit.rs` ≈ L30 (`fn strf …`) | **Error‑reporting granularity** | Returns `Option<String>`; missing fields cause a `String` failure pushed into `Report`. | `envelope.rs` assumes that missing mandatory fields are caught by the verification step and cause an `Err` (e.g., `EnvelopeError::MissingField`). | Low – both can survive, but the error type differs. | Either side; aligning audit.rs to return a typed error (e.g., `AuditError::MissingField { line, field }`) would make the two layers interchangeable. |
| 4 | `envelope.rs` ≈ L20 (`fn sig_key_path -> PathBuf`) | **Fallible I/O handling** | Returns `PathBuf`; the actual key‑reading function (not shown) likely returns `Result<[u8;32], std::io::Error>` or similar. | `audit.rs` never propagates `std::io::Error`; it treats all problems as logical validation failures. | Low – not a direct conflict, but shows envelope.rs uses `Result` for I/O while audit.rs does not. | **audit.rs** – if it ever needs to read files (e.g., loading a schema), adopt `Result` for I/O errors. |
| 5 | `envelope.rs` ≈ L15 (`pub const SIG_ALG: &str = "HS256"`) | **Algorithm agility assumption** | Hard‑codes HS256; verification functions reject any other alg via a `match` that returns `Err(EnvelopeError::UnsupportedAlg)`. | `audit.rs` has no notion of signature algorithms; it never validates a `sig` field. | Low – no direct clash, but indicates envelope.rs expects callers to handle algorithm‑specific errors, while audit.rs does not. | No change needed unless audit.rs starts to verify envelopes. |

**Evidence of disagreement**

- Audit functions (`integrity`, `semantics`) have signatures `fn(&[Map<String,Value>], &mut Report)` → `()`. They never return `Result`; all problems are pushed into `Report.failures` as plain `String`s.
- Envelope code (visible constants, `sig_key_path`, and the documented “verify refuses everything else”) follows the idiomatic Rust pattern: fallible operations return `Result<T, E>` where `E` is a domain‑specific enum (e.g., `EnvelopeError`). The snippet’s comment “Verifiers REJECT envelopes with a missing, malf
