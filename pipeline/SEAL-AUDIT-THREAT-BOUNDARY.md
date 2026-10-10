# SEAL-AUDIT THREAT BOUNDARY — frozen at the honest bound

**Decision, not code (Zack's doctrine, RIGOR-AUDIT.md R-2).**
Status: SEALED 2026-10-10. This is a boundary decision; it needs no
further waves, only enforcement.

## The boundary

The seal-time live-module audit (the code-identity fingerprinting in
`pipeline/code_snapshot.py`, snapshotted at import time and compared
at seal time) **catches accidental tears, not a malicious measurer
who controls the measurement environment.** J-019 stands. A
tamper → execute → restore cycle between audits is invisible by
construction — the audit's own documentation says this, and the audit
is right.

## What the evidence shows

- The threat model (in-process attacker who can mutate live modules)
  is modeled, never evidenced. No production tamper has ever been
  caught by the audit.
- Red-teaming the audit added net attack surface: waves 22–26 filed
  31 defects against the audit machinery itself (15 HIGH) — every
  wave-26 defect is about batch-21's audit, not the pipeline. Each
  hardening round produced a new defect farm.
- Continuing to harden a self-attesting measurer is the ritual R-2
  names: the docstring already admits the honest bound, then the
  waves kept going anyway.

## The freeze

**The baseline is frozen at the current implementation**
(batch-21 cycles 58–60 semantics). Consequences:

1. **No more in-process identity-fingerprint elaboration.** No new
   fingerprint surfaces, no new dunder coverage, no new
   descriptor/metaclass/closure handling — unless a concrete,
   independently-reproducible threat justifies it. "Independently
   reproducible" means: demonstrated outside the measurer's own
   environment (a real production tamper observed, or a red-team
   probe that survives an out-of-band re-execution). A new
   theoretical bypass shape against the in-process measurer is not
   justification — that is the arms race, and the arms race is over.
2. **The audit stays what it is:** an accidental-tear detector. It
   is advertised as such, never as tamper-evidence against a
   motivated measurer.
3. **The honest alternative** (DRIVER.md's own "move the anchor"
   doctrine) is out-of-band attestation — a measurer the attacker
   cannot reach. That is a different system, not a further hardening
   of this one. See LEDGER-CHECKPOINT-PROPOSAL.md for the analogous
   ledger-side decision.

## What happens to the freed red-team capacity

It goes to the mechanical layer, where the loop demonstrably
converges (R-4's process-bug record: J-001 kill gap, J-002 backoff,
J-004 goal-count, J-014 TTL sweep — all FIX-HOLDS), and to the
structural answers named in J008-J012-BEST-EFFORT.md. The seal-audit
is closed as a finding surface.
