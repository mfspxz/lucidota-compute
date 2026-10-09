# Burn execution exec-df41738d975b

- ts: 2026-10-08T20:42:27Z
- lane: nvidia
- task_id: task-5fa8038afcc9
- kind: audit_rs (round 7)
- objective: audit ledger.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b40a87ed683df805
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28960
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-df41738d975b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-df41738d975b.txt

## Output excerpt

**PUBLIC API TABLE**  
- `pub fn ledger_path() -> String` – returns the ledger file path from `PL_LEDGER` env or default.  
- `pub fn read_strict() -> Result<Vec<Map<String,Value>>, LedgerError>` – reads the file, rejects any non‑UTF‑8, non‑JSON‑object, missing/incorrect schema, or missing final newline (returns truncated‑line error).  
- `pub fn append(e: Map<String,Value>) -> Result<(), LedgerError>` – exclusively locks the file, reads the current tail, links `prev_hash`, adds schema/timestamps/actor/hash, writes a single record+newline, flushes and `fsync` (Unix only), then releases the lock.  
- `pub struct RepairReport { … }` – result of an explicit tail repair; fields describe where truncation occurred, what was removed, and the resulting ledger state.  
- `pub enum LedgerError { Io(String), Corrupt { line, msg }, Chain { line, msg } }` – error types used throughout the module.  

**EVIDENCE VIOLATIONS** (claims made without an evidentiary proof in the code)  
1. *“Corruption is a hard failure, never skipped.”* (file‑level comment) – the code returns `Err` on corruption, but the claim of “never skipped” is not justified for Windows where `fsync` is omitted (see durability claim below).  
2. *“Single write() … leaves at most one unterminated tail line … Never two partial writes.”* (comment inside `append`) – relies on `write_all` atomicity; no proof that a power loss cannot leave a partially written record that is still valid JSON (could bypass truncation detection).  
3. *“Repair … is allowed ONLY when the corruption is confined to the final line … Mid‑file corruption is refused.”* (comment in repair section) – the repair function is truncated in the snippet; no visible check that the first unparseable line is the file’s last line, so the claim lacks evidence.  

**PANIC SURFACES**  
- No `unwrap`, `expect`, `panic!`, or `unreachable!` outside `#[cfg(test)]` found in the provided fragment. Severity: N/A.  

**TOP 3 RISKS**  
1. **Missing durability on Windows** – the `fsync` call is guarded by `#[cfg(unix)]`; on Windows data may remain in OS buffers after `append` returns success, violating the durability claim. *Fix*: implement a Windows `FlushFileBuffers` call (or equivalent) and treat failure as `LedgerError::Io`.  
2. **Assumption of atomic single‑write** – the code assumes a crash mid‑`write_all` yields at most a truncated line; a power loss could leave a partially written but syntactically valid JSON object, which would be accepted as a good record, breaking the hash chain. *Fix*: write to a temporary file, `fsync`/`FlushFileBuffers`, then rename atomically over the ledger (or use `O_DSYNC`/`FILE_FLAG_WRITE_THROUGH`).  
3. **Unverified repair confinement rule** – the repair logic (not fully shown) may allow truncation mid‑file if the first unparseable line is not the final line, destroying evidence of tampering. *Fix*: after locating the first unparseable line, verify that its line number equals the total line count; if not, refuse re
