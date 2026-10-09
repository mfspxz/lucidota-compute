# Burn execution exec-735ed573cf1d

- ts: 2026-10-08T21:05:21Z
- lane: nvidia
- task_id: task-e5f4cf182ce9
- kind: audit_rs (round 14)
- objective: audit ledger.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7c961bc8fe79ec6a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 35091
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-735ed573cf1d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-735ed573cf1d.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Signature | Contract (inputs → outputs, invariants) |
|------|-----------|------------------------------------------|
| `ledger_path` | `pub fn ledger_path() -> String` | Returns the ledger file path from env `PL_LEDGER` or default; never fails. |
| `read_strict` | `pub fn read_strict() -> Result<Vec<Map<String, Value>>, LedgerError>` | Reads the whole file; returns empty vec if missing; fails on non‑UTF‑8, truncated final line, malformed JSON, non‑object top‑level, or schema ≠ 1. Guarantees every returned line is a valid schema‑1 object. |
| `append` | `pub fn append(mut e: Map<String, Value>) -> Result<(), LedgerError>` | Atomically appends a record under an exclusive lock: sets schema, prev_hash, timestamps, actor, computes hash & canonical form, writes record+newline, flushes, fsync (Unix). On success the ledger is extended by exactly one valid entry; on any error the file is unchanged. |
| `RepairReport` | `pub struct RepairReport { truncated_at_line: usize, removed_bytes: usize, removed_sha256: String, kept_records: usize, head_hash: String, reason: String }` | Holds the outcome of a successful tail‑repair: line where truncation occurred, bytes removed, their SHA‑256, count of kept records, hash of the new tail, and a human reason. |
| `LedgerError` | `pub enum LedgerError { Io(String), Corrupt { line: usize, msg: String }, Chain { line: usize, msg: String } }` | Error taxonomy used by the public functions; `Display` formats include line numbers for corrupt/chain errors. |

---

**EVIDENCE VIOLATIONS** (claims of provable integrity lacking an evidence path)

| Location | Issue | Line |
|----------|-------|------|
| `read_strict` – no verification of the `hash` field or hash‑chain linkage. The function claims to detect corruption but only checks schema/JSON; a ledger with correct schema but broken hashes would be accepted as valid. | 45‑80 (the loop that parses lines) |
| `append` – computes `prev_hash` by scanning existing `hash` fields but never validates that each scanned hash actually matches its record’s canonical form. Thus the link stored in `prev_hash` may be bogus, yet the append proceeds. | 115‑130 (the `for line in text.lines()` block) |
| `tail_hash` – unused; the comment about hash‑chain verification is not backed by any call site, creating a gap between documented intent and actual evidence. | 94‑98 (definition) |

---

**PANIC SURFACES**  
No `unwrap`, `expect`, `panic!`, or `unreachable!` appear outside `#[cfg(test)]`. All fallible operations are propagated via `Result` or guarded by prior checks (e.g., `raw.last().unwrap()` after `!raw.is_empty()`). Hence **no panic surfaces** in the current code.

---

**TOP 3 RISKS & REMEDIATIONS**

| # | Risk | Why it’s consequential | Concrete remediation |
|---|------|-----------------------|----------------------|
| 1 | **Missing hash‑chain verification on read** – corruption of historical records can go unnoticed, violating the ledger’s tamper‑evidence 
