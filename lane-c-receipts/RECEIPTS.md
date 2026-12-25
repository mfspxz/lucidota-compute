# Lane C blocker receipts (NIM 296 rows 87-92, 99-102, 175-178, 180, 190, 287)

Probe: `probe_custody_connectors.py` — 17/17 PASS (offline, no NIM, no secrets).
Louisiana tests: `cargo test --offline -j1 -p luci2ota-core -p luci2ota-runtime
-p luci2ota-bin` in `aggravated-98-wave2/louisiana-recovered/src` (result in
integration ledger test_result).

## Louisiana recovered rows 87, 88, 175, 178, 180, 190, 287
Source recovered + hash-pinned in `aggravated-98-wave2/louisiana-recovered/`
(PROVENANCE.md, MANIFEST.json; repomix sha256 ac157850…). Symbols verified by
probe; crate tests executed. BLOCKER: recovered tree has no git custody and
the merge target is Zack's decision (`louisiana-staging-merge/DECISION-REPORT.md`:
standalone tree vs organelles workspace vs OPERATION-LOUISIANA skeleton;
staging branch uncommitted by design). Lane does not decide it, does not init
a repo over recovered source, does not commit staging. Integration completes
when Zack picks the merge target and the tree lands in git.

## Custody DISPROVEN rows 89, 176, 177
Bounded search executed by probe over all recovered Louisiana crate sources
(1,806,852 bytes): `WorkflowExecutor`/`workflow_executor` (89),
`strategy_registry`/`StrategyRegistry` (176),
`inference_metrics_and_budget_gate`/`budget_gate` (177) — 0 hits each.
BLOCKER: no local source exists to integrate; custody elsewhere UNKNOWN.
Retire-or-custody-hunt is the prerequisite; inventing the mechanism would be
fake closure.

## NVIDIA NIM rows 90, 99, 100, 101, 102
Consumer references verified by probe: model IDs for 99-102 present in
`exchange/worker.js`; connector CLI present at
`custom-connectors/custom.legacy-nvidia-nim/bin/nvidia-nim` (row 90).
BLOCKER: serving status can only be proven by firing a NIM call, which this
lane is forbidden to do (no NIM firing). Row 99's worker.js comment claims
nemotron-3-ultra-550b-a55b retired 404 — comment only, not executed evidence.
Prerequisite: one authorized NIM probe per model in the fire phase.

## Connector rows 91 (GitHub MCP), 92 (Google Drive)
Custody existence verified: `/opt/hatch/connectors/github/CONNECTOR.md`,
`/opt/hatch/connectors/google_drive/CONNECTOR.md` present; system path, not
editable by a lane. BLOCKER: live connector status probe is outside this
lane's authorization (no connector call authorized in brief). Prerequisite:
parent/Zack-authorized live status check.
