# Burn execution exec-373336f0b8b4

- ts: 2026-10-08T20:11:54Z
- lane: nvidia
- task_id: task-6c52b9b160ea
- kind: audit_rs (round 0)
- objective: audit envelope.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 41c626933f1bbee9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23091
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-373336f0b8b4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-373336f0b8b4.txt

## Output excerpt

**PUBLIC API TABLE**

| Pub Item | Signature | Contract (inputs → outputs, invariants) |
|----------|-----------|------------------------------------------|
| `sign_bytes` | `pub fn sign_bytes(key: &[u8], canonical_nosig: &str) -> String` | *Inputs*: `key` – 32‑byte authority key; `canonical_nosig` – UTF‑8 string that is the canonical JSON envelope **without** the `seal` and `sig` fields. *Output*: String of the form `"HS256:<hex>"` where `<hex>` is the HMAC‑SHA256 of `canonical_nosig` under `key`. *Invariant*: The algorithm prefix is always `SIG_ALG` ("HS256"); the function does not validate `key` length or the shape of `canonical_nosig` – callers must supply a correctly‑formed key and canonical envelope. |
| `verify_sig_str` | `pub fn verify_sig_str(key: &[u8], sig: &str, canonical_nosig: &str) -> Result<(), String>` | *Inputs*: `key` – 32‑byte authority key; `sig` – string expected to be `"ALG:hex"`; `canonical_nosig` – same canonical envelope bytes as used for signing. *Output*: `Ok(())` if the MAC verifies; otherwise `Err` with a descriptive message. *Invariant*: The function checks that the algorithm prefix equals `SIG_ALG`, decodes the hex payload, recomputes the HMAC with `key` over `canonical_nosig`, and compares the two MACs in constant time. No panic is performed on malformed input – all errors are returned as `Result`. |

*(No `pub struct`s are defined in the excerpt.)*  

---

**EVIDENCE VIOLATIONS**  
*(Places where an envelope could be accepted as “proven” without checking the evidence chain or claim integrity)*  

| Location (approx. line) | Why it is an evidence gap |
|--------------------------|---------------------------|
| `verify_sig_str` (the function that is called to authenticate an envelope) | Only validates the MAC. It does **not** verify that `env["prev_hash"]` matches the seal of the predecessor envelope (or `GENESIS`), that `env["payload_hash"]` matches a SHA‑256 of `env["payload"]`, that `env["status"]` is one of the allowed values, that `env["env"]` equals `ENV_VERSION`, or that `env["ts"]` is a valid RFC3339 UTC timestamp. An attacker could forge an envelope with a valid signature but arbitrary (or missing) evidence fields and still pass verification. |
| `sign_bytes` (used by `wrap` – not shown but implied) | The function signs whatever `canonical_nosig` the caller provides. If the caller omits or tampers with fields such as `prev_hash`, `payload_hash`, or `status`, the resulting signature will still be considered valid by `verify_sig_str`. Thus the signing path does not enforce evidence integrity. |
| (Potential) missing validation of `env["actor"]` and `env["claim_id"]` – not shown in the snippet but required for a complete evidence path. | Absence of checks means an envelope could be accepted even if the actor or claim identifier is malformed or unrelated to the actual claim. |

---

**PANIC SURFACES**  
*(All `unwrap`, `expect`, `panic!`, `unreachable!` outside `#[cfg(test)]`, with severity and a one‑line fix)
