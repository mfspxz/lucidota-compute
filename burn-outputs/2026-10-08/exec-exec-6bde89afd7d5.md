# Burn execution exec-6bde89afd7d5

- ts: 2026-10-08T20:39:09Z
- lane: nvidia
- task_id: task-431f3e12f32d
- kind: audit_rs (round 6)
- objective: audit ledger.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6fcbbe07a70f0632
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25029
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6bde89afd7d5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6bde89afd7d5.txt

## Output excerpt

**PUBLIC API TABLE**

| Name | Type | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| `ledger_path()` | `fn() -> String` | Returns the ledger file path from env `PL_LEDGER` or the default `"/home/hatch/workspace/proof-ledger/ledger.jsonl"`. No I/O performed. |
| `read_strict()` | `fn() -> Result<Vec<Map<String, Value>>, LedgerError>` | Reads the ledger file; returns empty vec if file missing. Fails on I/O errors, non‑UTF‑8, missing/newline‑terminated final line, non‑object JSON, or schema ≠ 1. Guarantees every returned element is a JSON object with `"schema":1`. |
| `append(e: Map<String, Value>)` | `fn(Map<String, Value>) -> Result<(), LedgerError>` | Atomically appends a record: locks file, reads tail to obtain previous hash, inserts `schema=1`, `prev_hash`, timestamps, default `actor`, computes `hash` via `canon::hash_record`, writes canonical JSON line + newline, flushes, `fsync`s (Unix), then releases lock. On success the file is durable and the new record links to the previous hash. |
| `RepairReport` | `struct { truncated_at_line: usize, removed_bytes: usize, removed_sha256: String, kept_records: usize, head_hash: String, reason: String }` | Produced by a tail‑repair operation; fields describe where truncation occurred, how many bytes were removed, their SHA‑256, how many valid records remain, the hash of the new tail, and a human‑readable reason. No methods; purely a data carrier. |

---

**EVIDENCE VIOLATIONS**  
*(Places where a claim of “PROVEN/verified” could be recorded without an explicit evidence trail)*  

1. **Missing hash‑chain verification on read** – `read_strict()` only checks schema and JSON validity (lines 71‑92). It never recomputes `hash` or verifies that `prev_hash` matches the hash of the prior entry, so the claim “hash‑chain verification” lacks evidence.  
2. **Reliance on stored `hash` without validation** – In `append()` the previous hash is taken directly from the file (`prev = h.to_string();` line 115). The code assumes the stored `hash` field is correct but never proves it (no recomputation/comparison).  
3. **Repair assumes torn bytes are a single partial line** – `parse_line()` is used to locate the first unparseable line (line 176). The repair truncates at that point without verifying that the removed bytes correspond to exactly one incomplete write; a malformed line earlier would be treated as evidence‑free truncation.

---

**PANIC SURFACES**  
*(All `unwrap`, `expect`, `panic!`, `unreachable!` outside `#[cfg(test)]`)*  

None found. Every fallible operation is handled via `Result`/`map_err` or `unwrap_or`. No explicit panics in the production code.

---

**TOP 3 RISKS**  

| # | Risk | Why it matters | Concrete remediation |
|---|------|----------------|----------------------|
| 1 | **No hash‑chain verification on read** – Accepts ledgers where `hash` or `prev_hash` fields are incorrect, breaking the immutability guarantee. | An attacker or silent bit‑fl
