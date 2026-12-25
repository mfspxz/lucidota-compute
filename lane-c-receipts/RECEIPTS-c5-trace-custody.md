# C5 TRACE integration receipt — custody (9 slots, 2026-12-24)

No NIM fired. Source: nim-third-1000 quarantine/results.jsonl usable TRACE, mapped to C5
slots by ledger source_job; binding re-verified per slot by job id across ledger, calls.csv,
binding-manifest (staged sha recomputed), staged prompt Job ID + Registry identity
(row/registry_id/owner), and content job_id/registry_id — see probe. Adjudication vs full
local source (transport/production anchor + source-mechanism anchor per slot); excerpt-bound
CUSTODY_BLOCKED resolved where full source exists. Cargo deferred: MemAvailable <800MB
build floor at probe time; python probe is the test artifact for this lane.

Probe: `lane-c-receipts/probe_c5_trace_custody.py --self-test` (negative controls: permuted row, bogus anchor).

| slot | job | adjudication | status | blocker/residual |
|---|---|---|---|---|
| C5-R087 | LUC-NIM-1000-0059 | PROVEN | integrated-blocker-receipt | Done |
| C5-R088 | LUC-NIM-1000-0060 | PROVEN | integrated-blocker-receipt | fn revoke |
| C5-R180 | LUC-NIM-1000-0075 | PROVEN | integrated-blocker-receipt | seal |
| C5-R287 | LUC-NIM-1000-0097 | UNKNOWN | integrated-blocker-receipt | DefaultDenyPolicy |
| C5-R261 | LUC-NIM-1000-0090 | DISPROVEN | integrated-blocker-receipt | lease_expiry |
| C5-R262 | LUC-NIM-1000-0091 | DISPROVEN | integrated-blocker-receipt | spend_authority |
| C5-R263 | LUC-NIM-1000-0017 | DISPROVEN | integrated-blocker-receipt | checkClaimBinding |
| C5-R264 | LUC-NIM-1000-0022 | DISPROVEN | integrated-blocker-receipt | ballot_policy |
| C5-R265 | LUC-NIM-1000-0092 | DISPROVEN | integrated-blocker-receipt | LANES_KV |

Totals: {'integrated-blocker-receipt': 9} adjudication {'PROVEN': 3, 'UNKNOWN': 1, 'DISPROVEN': 5}.
