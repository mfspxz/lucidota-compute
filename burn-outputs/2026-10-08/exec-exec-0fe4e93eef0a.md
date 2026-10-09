# Burn execution exec-0fe4e93eef0a

- ts: 2026-10-08T20:38:14Z
- lane: nvidia
- task_id: task-5553274fb750
- kind: cross_review (round 5)
- objective: cross-file contract agreement: audit.rs vs ledger.rs
- task_class: reasoning value: 0.7
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4e93105a3e57f407
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20234
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0fe4e93eef0a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0fe4e93eef0a.txt

## Output excerpt

**Mismatch summary**

| # | File (approx. line) | What is expected / used | What is actually present | Severity | Which side should change | Reason |
|---|---------------------|------------------------|--------------------------|----------|--------------------------|--------|
| 1 | `audit.rs` – inside `integrity()` (around line 30‑35 in the snippet) | Calls `ledger::verify_chain(entries)` and expects it to return `Result<(), LedgerError>` | `ledger.rs` does **not** expose a public function named `verify_chain` (only `read_strict`, `append`, `ledger_path`, and private helpers) | **Blocking** – the audit code will not compile/link if `verify_chain` is missing | **ledger.rs** – add a public `fn verify_chain` with the signature `fn verify_chain(entries: &[Map<String, Value>]) -> Result<(), LedgerError>` | The audit layer assumes the ledger layer can verify the hash‑chain; without this function the contract between the two modules is broken. |
| 2 | `audit.rs` – `integrity()` error handling (line ≈ 38) | Treats any error from `ledger::verify_chain` as something that implements `std::fmt::Display` (uses `format!("integrity: {}", e)`) | `ledger.rs` defines `LedgerError` with a `Display` implementation, so this part **matches** | – | – | No change needed; the error‑type contract is satisfied. |
| 3 | `audit.rs` – `integrity()` signature (line ≈ 20) | Takes `entries: &[Map<String, Value>]` and `rep: &mut Report` | `ledger.rs` provides `read_strict() -> Result<Vec<Map<String, Value>>, LedgerError>` – the owned `Vec` can be borrowed as a slice, so the envelope assumption matches | – | – | No change needed. |
| 4 | `audit.rs` – `semantics()` etc. (not shown in ledger) | No direct ledger calls; only uses `model` and `time` | – | – | – | No mismatch visible in the provided snippets. |

**Evidence of agreement (where they match)**  

* Both modules use the same `LedgerError` enum (`Io`, `Corrupt`, `Chain`) and its `Display` implementation – audit’s `format!("integrity: {}", e)` works because `LedgerError::fmt` produces a string.  
* The envelope type `Map<String, Value>` (from `serde_json`) is used identically in both files for JSON objects.  
* `ledger::read_strict` returns a `Vec<Map<String, Value>>`; audit functions accept `&[Map<String, Value>]`, which is a valid borrow of that vector.  

Thus, aside from the missing `verify_chain` function, the error types, envelope assumptions, and public‑function contracts are compatible.

---

### Smallest deterministic CI check to catch the mismatch

Add a **compile‑time unit test** in `ledger.rs` that attempts to call the expected function. If the function is missing or has the wrong signature, the test will fail to compile.

```rust
#[cfg(test)]
mod ledger_contract_tests {
    use super::*;
    use serde_json::{Map, Value};

    /// Verify that the public chain‑verification function exists with the
    /// exact signature expected by audit.rs.
    #[test]
    fn verify_chain_exists() {
        // An empty slice is a 
