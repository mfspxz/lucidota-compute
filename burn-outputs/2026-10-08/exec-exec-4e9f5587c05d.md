# Burn execution exec-4e9f5587c05d

- ts: 2026-10-08T20:45:35Z
- lane: nvidia
- task_id: task-c0af7eb9ecc1
- kind: audit_rs (round 8)
- objective: audit ledger.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9e2c44af92e3947f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22629
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4e9f5587c05d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4e9f5587c05d.txt

## Output excerpt

**PUBLIC API TABLE**

| Symbol | Kind | Contract (inputs → outputs, invariants) |
|--------|------|------------------------------------------|
| `ledger_path` | `pub fn` | `() → String` – returns the ledger file path from env `PL_LEDGER` or a hard‑coded default. |
| `LedgerError` | `pub enum` | Error type for I/O, corrupt lines, and chain violations; implements `Display` with line‑number context. |
| `read_strict` | `pub fn` | `() → Result<Vec<Map<String,Value>>, LedgerError>` – reads the whole file, rejects any non‑JSON, non‑schema‑1, or missing‑newline tail; guarantees every returned entry is a valid schema‑1 object. |
| `append` | `pub fn` | `Map<String,Value> → Result<(),LedgerError>` – exclusively locks the file, links the new entry to the current tail hash, writes a single record+newline, flushes, fsyncs, then releases lock; all‑or‑nothing durability. |
| `RepairReport` | `pub struct` | Holds outcome of a tail‑truncation repair: line of truncation, bytes removed, SHA‑256 of removed data, kept record count, resulting head hash, and reason. |
| `sha_hex` | `fn` (internal) | `&[u8] → String` – returns lower‑case hex SHA‑256 digest. |
| `parse_line` | `fn` (internal) | `&str → Result<Map<String,Value>,String>` – parses a line as JSON, ensures top‑level object and schema 1, returns the map or an error string. |

---

**EVIDENCE VIOLATIONS**  
*(Places where a claim of “PROVEN/verified” could be recorded without an actual evidence path)*  

1. **Missing hash verification on read** – The ledger claims hash‑chain integrity, but `read_strict` never checks that the `hash` field matches the canonical hash of the record, nor that `prev_hash` equals the previous record’s hash. A corrupted hash would be silently accepted.  
   - **Location**: `read_strict` function, lines ~45‑70 (the loop that parses each line).  

2. **Unchecked unlock result** – The comment states “All‑or‑nothing” durability, yet the result of `fs2::FileExt::unlock(&f)` is ignored (`let _ = …`). If unlocking failed, a lock could remain held, violating the exclusivity guarantee for subsequent operations.  
   - **Location**: `append` function, line ~115 (`let _ = fs2::FileExt::unlock(&f);`).

---

**PANIC SURFACES**  
*(unwrap / expect / panic! / unreachable! outside #[cfg(test)])*  

- **None**. The file uses only `Result` combinators and `unwrap_or` (which supplies a default); no explicit `unwrap`, `expect`, `panic!`, or `unreachable!` appears in non‑test code.

---

**TOP 3 RISKS**

| # | Risk | Why it’s consequential | Concrete remediation |
|---|------|------------------------|----------------------|
| 1 | **Missing hash verification on read** | Allows undetected corruption of the ledger; breaks the core claim of tamper‑evidence. | Add a verification step in `read_strict`: after parsing an object, compute `canon::hash_record(&Value::Object(m))?` and compare it to `m.get("hash").and_then(|v|v.as_str())`. Return `LedgerError::Corrupt` on mismatch. |
| 2 | **Ignored unlock result** | 
