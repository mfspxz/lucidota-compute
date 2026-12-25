# C5 TRACE integration receipt — compute (16 slots, 2026-12-24)

No NIM fired. Source: nim-third-1000 quarantine/results.jsonl usable TRACE, mapped to C5
slots by ledger source_job; binding re-verified per slot by job id across ledger, calls.csv,
binding-manifest (staged sha recomputed), staged prompt Job ID + Registry identity
(row/registry_id/owner), and content job_id/registry_id — see probe. Adjudication vs full
local source (transport/production anchor + source-mechanism anchor per slot); excerpt-bound
CUSTODY_BLOCKED resolved where full source exists. Cargo deferred: MemAvailable <800MB
build floor at probe time; python probe is the test artifact for this lane.

Probe: `lane-c-receipts/probe_c5_trace_compute.py --self-test` (negative controls: permuted row, bogus anchor).

| slot | job | adjudication | status | blocker/residual |
|---|---|---|---|---|
| C5-R218 | LUC-NIM-1000-0076 | PROVEN | integrated | DispatchRecord |
| C5-R219 | LUC-NIM-1000-0077 | PROVEN | integrated | raise OperatorDispatch |
| C5-R220 | LUC-NIM-1000-0078 | PROVEN | integrated | MUSE_PROPOSES_GOVERNOR_DISPOSES |
| C5-R221 | LUC-NIM-1000-0019 | PROVEN | integrated | demote_on_register |
| C5-R223 | LUC-NIM-1000-0080 | PROVEN | integrated | def seal |
| C5-R224 | LUC-NIM-1000-0081 | PROVEN | integrated | Cf |
| C5-R225 | LUC-NIM-1000-0082 | PROVEN | integrated | HS256 |
| C5-R226 | LUC-NIM-1000-0083 | PROVEN | integrated | falsification |
| C5-R227 | LUC-NIM-1000-0026 | DISPROVEN | integrated-blocker-receipt | What recovery does NOT do |
| C5-R228 | LUC-NIM-1000-0084 | PROVEN | integrated | mark_done |
| C5-R229 | LUC-NIM-1000-0020 | PROVEN | integrated | ESTABLISHED |
| C5-R230 | LUC-NIM-1000-0085 | PROVEN | integrated | OWNERSHIP |
| C5-R231 | LUC-NIM-1000-0086 | PROVEN | integrated | corrupt |
| C5-R232 | LUC-NIM-1000-0087 | UNKNOWN | integrated-blocker-receipt | SELF-AUDIT |
| C5-R233 | LUC-NIM-1000-0088 | PROVEN | integrated | def execute |
| C5-R234 | LUC-NIM-1000-0089 | PROVEN | integrated | def acquire |

Totals: {'integrated': 14, 'integrated-blocker-receipt': 2} adjudication {'PROVEN': 14, 'DISPROVEN': 1, 'UNKNOWN': 1}.
