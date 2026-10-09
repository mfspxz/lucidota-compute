# Burn execution exec-77c5f3d04846

- ts: 2026-10-08T20:38:54Z
- lane: nvidia
- task_id: task-4d25af788363
- kind: audit_rs (round 6)
- objective: audit envelope.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: fab058799c931b54
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20670
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-77c5f3d04846"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-77c5f3d04846.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Signature | Contract (inputs → outputs, invariants) |
|------|-----------|------------------------------------------|
| `pub fn sign_bytes(key: &[u8], canonical_nosig: &str) -> String` | `key` – 32‑byte authority key; `canonical_nosig` – envelope JSON **without** `seal` and `sig` fields, already canonically ordered. Returns `"HS256:<hex>"` where `<hex>` is HMAC‑SHA256(key, canonical_nosig). Invariant: output always begins with `SIG_ALG` (`HS256:`). |
| `pub fn verify_sig_str(key: &[u8], sig: &str, canonical_nosig: &str) -> Result<(), String>` | `key` – authority key; `sig` – string of form `"ALG:hex"`; `canonical_nosig` – same input as for `sign_bytes`. Returns `Ok(())` if `alg == SIG_ALG` and the hex decodes to a MAC that matches `hmac_sha256(key, canonical_nosig)`. Returns `Err` with a descriptive message on any format, algorithm, or MAC mismatch. No panic on valid inputs. |
| `pub const ENV_VERSION: &str = "lucidota-receipt/1"` | Envelope version string; verifiers must reject any envelope with a different value. |
| `pub const GENESIS: &str = "GENESIS"` | Special `prev_hash` value indicating the first envelope in a chain. |
| `pub const STATUSES: [&str; 3] = ["claimed", "established", "authorized"]` | Valid values for the `status` field; any other value is invalid. |
| `pub const SIG_ALG: &str = "HS256"` | Only accepted signature algorithm tag; used by `sign_bytes`/`verify_sig_str`. |

*(No `pub struct` appears in the supplied excerpt.)*  

---

**EVIDENCE VIOLATIONS**  
- **Missing payload‑hash validation** – The envelope stores `payload_hash` (SHA‑256 over the canonical `payload`) but the verification logic only checks the signature over the canonical envelope *including* that hash field. If the stored hash does not match the actual `payload`, the signature still verifies because it signs the (incorrect) hash value. Thus a receipt can be marked **PROVEN**/verified without an evidence path linking the payload to its hash.  
  *Location*: The verification occurs in `verify_sig_str` (line ≈ 78 in the full file) where it compares the MAC; there is no separate check that `payload_hash == sha256(canonical_json(payload))`.  
- **Missing prev‑hash chain validation** – The `prev_hash` field is intended to bind envelopes into a chain, yet the verification routine does not confirm that `prev_hash` matches the `seal` of the previous envelope. An attacker could replay or forge envelopes with arbitrary `prev_hash` values and still pass signature verification.  
  *Location*: Same verification point (`verify_sig_str`); no chain‑integrity check is performed.  

---

**PANIC SURFACES**  
| Site (line‑approx) | Code | Severity | Fix |
|--------------------|------|----------|-----|
| `verify_sig_str` – line ≈ 84 | `let want = unhex(want_hex.split_once(':').unwrap().1).unwrap();` | Medium | Replace the double `unwrap` with proper error handling: use `split_once` returning `Option`, map to `Err`, and propagate `unhex` errors. |
| 
