# WAVE ACCOUNTING — the reconciliation rule

**Decision, not code (Zack's doctrine, RIGOR-AUDIT.md R-4/R-10).**
Enforced as machine rule in `rigor_policy.yaml` (`wave_accounting`)
and computed by `pipeline/wave_reconcile.py`.

## The rule

**Publish only after reconciliation.** A wave's results are not
publishable as prose totals, a scoreboard line, or a "wave complete"
claim until `wave_reconcile --wave N` has run and its table is
attached to the wave's record.

**Never collapsed into one score.** The table reports seven separate
numbers: new defects, verified closures, reopened defects, standing
HIGH, class-level coverage, integrity failures, unknown claims. No
aggregate, no "wave score", no weighted index. The moment two of
these are folded into one number, the number starts lying: discovery
is cheap and closure is expensive, and a single score always rewards
the cheap half.

**A wave finding 20 and closing 0 must not outrank one closing 5.**
Throughput inversion (R-4) is the failure this rule exists to stop:
waves 19–25 filed 37 defects with ~0 closed while standing HIGH
doubled. A wave that files 20 new defects and closes 0 has moved the
backlog the wrong direction; a wave that closes 5 has moved it the
right one. Any ranking, celebration, or "progress" narrative that
rewards finding over closing is dishonest accounting.

## What counts as a verified closure

Only a `kind=fix-claim` falsification entry with
`evidence_verdict=PROVEN` (rigor_policy schema) counts as a verified
closure. Register headings marked RESOLVED/RESOLUTION are **closure
claims**, not verified closures — they are reported on a separate
line and never summed with the verified number. Pre-policy waves
honestly report 0 verified closures: the schema did not exist, so
the data does not exist, and "0" is the truth, not a gap to backfill.

## Reopened defects are first-class

A defect that was claimed fixed and later bypassed is a reopened
defect, and it is counted separately from both new findings and
closures. The bypass is mirrored into the falsification ledger
(`kind=claim-supersede` + `supersedes_claim_id` +
`defeating_probe_ref`) — the claim log and the defeat log are one
book (R-1). The register's bypass history ("bypassed wave6 →
re-fixed batch5") is reconciled against the ledger's supersede
records; a bypass that appears in the register but not the ledger is
reported as a bookkeeping gap, not silently dropped.

## Standing HIGH is always reported

Every reconciliation reports the register-wide standing HIGH count,
not just the wave's delta. A wave that closes 5 but leaves standing
HIGH at 32 has not converged; the number stays visible until it is
under 10 (R-4 triage threshold).

## Class-level coverage

Reported as the scope distribution of the wave's fix-claim entries
(INSTANCE_ONLY vs CLASS). No fix-claim entries for the wave means
class-level coverage is **UNKNOWN**, not zero — absence of data is
not data of absence.

## Integrity failures and unknown claims

The reconciliation includes the local chain check result (integrity
failures) and the count of ledger entries with no evidence verdict
(unknown claims, including grandfathered legacy entries). A wave
whose books don't verify doesn't get to publish a clean score.
