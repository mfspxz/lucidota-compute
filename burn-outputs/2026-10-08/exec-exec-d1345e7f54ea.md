# Burn execution exec-d1345e7f54ea

- ts: 2026-10-08T21:09:34Z
- lane: nvidia
- task_id: task-f872c149709b
- kind: audit_rs (round 15)
- objective: audit context.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 803e7da51465a145
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20355
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d1345e7f54ea"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d1345e7f54ea.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Type | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| `Receipt` | `pub struct` | `body: String` – receipt payload (deterministic).<br>`hash: String` – SHA‑256 hex of `body`.<br>Invariant: `hash == sha_hex(&body)`. |
| `build` | `pub fn` | `build(project: &str) -> Result<Receipt, StoreError>`<br>Inputs: project name.<br>Outputs: `Receipt` with deterministic body and hash.<br>Invariants: body follows fixed field order, all internal vectors are sorted, no external state is invented (PL state degrades gracefully). |

---

**EVIDENCE VIOLATIONS**  
- Line ≈ 70 (`let pl = pl_state();`) – PL state is taken verbatim from the external binary; no check that each claim’s `proven`/`implemented`/`deployed` flags are backed by an evidence artifact in the ledger.  
- Line ≈ 78 (`for r in rows { … if r[dim] == "failed" { … }`) – The routine records a PL failure as a violation without verifying that the failure corresponds to a missing evidence path; it treats the binary’s output as ground truth.  
- Line ≈ 84 (`violations.sort(); violations.dedup();`) – Violations derived from PL state are added to the receipt body, implying a verified provenance that may lack an evidence trail.

---

**PANIC SURFACES** (outside `#[cfg(test)]`)  
| Location | Expression | Severity | One‑line fix |
|----------|------------|----------|--------------|
| `build` – `let sup = &all["supersessions"];` | Indexing `BTreeMap` with a hard‑coded key | **High** (panics if key missing) | Use `all.get("supersessions").expect("supersessions kind missing")` or return `Err`. |
| `build` – `let mut principles: Vec<&Map<String, Value>> = all["constitution"].iter().collect();` | Indexing `all["constitution"]` | **Medium** | Replace with `all.get("constitution").into_iter().flat_map(|v| v.iter()).collect()`. |
| Same pattern for `all["contracts"]`, `all["decisions"]` | Indexing `BTreeMap` | **Medium** | Same fix as above. |
| `pl_state` – `let v: Value = serde_json::from_slice(&out.stdout).ok()?;` | `?` propagates `None`; not a panic – **safe**. |
| `pl_state` – `let arr = v.as_array()?;` | Same – **safe**. |
| `git` – `Some(String::from_utf8_lossy(&out.stdout).trim().to_string())` | No panic – **safe**. |
| `head_hash` – `.unwrap_or(store::GENESIS).to_string()` | No panic – **safe**. |
| `strf` – `.unwrap_or("").to_string()` | No panic – **safe**. |

---

**TOP 3 RISKS**  
1. **Hard‑coded BTreeMap indexing** – If the store’s `KINDS` change or a kind is omitted, the build panics, breaking receipt generation. *Fix:* Replace all `all["kind"]` accesses with `all.get("kind")` and propagate a `StoreError::MissingKind`.  
2. **Trusting PL binary output without evidence verification** – The receipt may record PL‑derived violations or next actions that lack a corresponding evidence artifact, violating the proof‑ledger’s provenance guarantee. *Fix:* After obtaining `pl_state()`, cross‑check each claim’s `proven` flag again
