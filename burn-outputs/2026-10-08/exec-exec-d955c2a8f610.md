# Burn execution exec-d955c2a8f610

- ts: 2026-10-08T20:56:28Z
- lane: nvidia
- task_id: task-2a8d0386d045
- kind: audit_rs (round 11)
- objective: audit lib.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ebf8dfd7728500b8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 9534
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d955c2a8f610"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d955c2a8f610.txt

## Output excerpt

**PUBLIC API TABLE**  
*(No `pub fn` or `pub struct` defined in the file.)*  

| Item | Signature | One‑line contract |
|------|-----------|-------------------|
| — | — | — |

**EVIDENCE VIOLATIONS**  
*No code present that could record a PROVEN/verified claim without an evidence path.*  

- No violations → N/A  

**PANIC SURFACES**  
*No `unwrap`, `expect`, `panic!`, or `unreachable!` outside `#[cfg(test)]`.*  

- No surfaces → N/A  

**TOP 3 RISKS**  
*The file contains only module re‑exports; no executable logic is present, so there are no actionable risks.*  

1. **Risk:** None identified.  
   **Remediation:** N/A  
2. **Risk:** None identified.  
   **Remediation:** N/A  
3. **Risk:** None identified.  
   **Remediation:** N/A  

**DETERMINISTIC CI CHECKS (per finding)**  
Since no findings were reported, no additional checks are required. If future code is added, the following generic checks would catch the corresponding issue classes:

| Issue class | Deterministic check |
|-------------|---------------------|
| Missing evidence path for PROVEN claim | Enforce that any function annotated with `#[track_caller]` or a custom `#[proven]` attribute must call a verifier function returning `Result<(), VerificationError>` and propagate the `Result`. |
| Panic surface (unwrap/expect/panic!/unreachable!) | Run `cargo clippy -- -D unwrapping-result -D unwrapping-option -D panic -D unreachable-pub` as part of CI. |
| Undocumented public API | Run `cargo doc -- --no-deps --document-private-items` and fail if any `pub` item lacks a doc comment. |
