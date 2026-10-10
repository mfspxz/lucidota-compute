# LEDGER CHECKPOINT PROPOSAL — the out-of-band auditor

**Status: PROPOSAL. Decision needed from Zack (see §5).**
RIGOR-AUDIT.md R-3: the falsification ledger is DISPROVEN as
tamper-evident as deployed. DRIVER.md's "Same-domain honesty"
section prescribes the fix and it has no owner. This doc is the
prescription, priced.

## 1. What `falsification publish-head` already does

`python3 -m pipeline.falsification publish-head` publishes the
current chain head (`seq` + `entry_hash`) to the proof-ledger under
claim `falsification-chain-head` (latest-wins). `verify()` compares
the log tail against the latest published head.

What that buys: a tripwire for the **incompetent** variant — an
attacker who rewrites the log but doesn't publish a new head is
caught by the comparison. A **knowledgeable** attacker who also
publishes a head leaves a visible assertion in the shared ledger,
unlike the silent witness rewrite. That is the documented boundary.

What it does NOT buy: independence. The proof-ledger lives on the
same VM as the writer. The wave-13 dual rewrite (log + ledger,
0.57s, `pl audit` rc=0) proved a full-VM writer forges consistently.
`publish-head` is an in-domain tripwire, not an out-of-band auditor.

## 2. The proposal: an out-of-band checkpoint

After every `publish-head` (or on a schedule the operator chooses),
copy three values to a store the pipeline cannot rewrite:

- `seq` — the chain sequence at copy time
- `head_hash` — the `entry_hash` of the tail entry
- `legacy_prefix_sha256` — the pre-chain history digest

The pipeline NEVER writes to this store. Only a parent agent or
human operator refreshes it, after verifying the log against its
in-band anchors (witness file, proof-ledger pin) first.

A stepping-stone already exists:
`~/workspace/dogfood/audit/oob-heads/compute.json` (parent-agent
manual copy; its README states the policy). It is same-VM, so it is
a tripwire upgrade, not true independence — but it is the right
shape, and the consumer protocol below already applies to it.

## 3. Candidate stores (no new accounts created — that is Zack's call)

**Option A — Zack's notebook (manual).** He copies the three values
after `publish-head`, on paper or in a local file the VM cannot
reach. Cheapest, zero infrastructure, trust = his eyes. Cost: his
attention per refresh. Best for: low-frequency, high-trust anchoring.

**Option B — the Notion ledger mirror.** The ops ledger
(`~/ledger/`) already mirrors into Zack's Notion workspace
("Zachary cameron's Space", thundering-spur-ac4) via the
track-C sync script
(`~/workspace/dogfood/track-c/ledger-notion-sync.py`,
watermarked/idempotent, data source
`59b52cbf-f447-45a3-bea5-be3586f3a329`). A checkpoint row (seq,
head_hash, legacy_prefix_sha256, copied_at) per publish-head would
ride the existing mirror. The pipeline cannot rewrite Notion history
(writes go through the sync script; Notion keeps version history),
so this is genuinely outside the writer's write domain — with the
standing caveat that Notion is third-party cloud (privacy doctrine:
checkpoint values only, never log contents). No new account needed;
the mirror exists today. Best for: automatic, auditable, remote.

**Option C — a second machine.** He has/can run his own server. An
append-only file there (ssh copy on refresh, never writable by the
pipeline's credentials) is the strongest option and the only one
that survives a full-VM compromise. Cost: setup + credential
hygiene. Best for: the anchor of record once the loop matters
enough to defend.

Recommendation: **B now, C when the stakes justify it, A as the
ceremony** (the notebook copy is the human-readable ceremony that
makes B/C checkable without tooling).

## 4. What the consumer must do

The checkpoint is useless without a consumer protocol:

1. Fetch the checkpoint (seq_c, head_c, prefix_c).
2. Run `verify()` on the log; read the tail (seq_t, head_t) and the
   legacy-prefix digest.
3. Require seq_t >= seq_c, head at seq_c == head_c (recompute the
   chain up to seq_c if needed), prefix digest == prefix_c.
4. **Missing checkpoint → integrity status UNKNOWN, never PROVEN.**
   A stale checkpoint (seq_c < seq_t) attests only history up to
   seq_c; everything after is UNKNOWN.

This is now the policy default, implemented in
`rigor_policy.integrity_status()` and wired into
`falsification verify`: with no ledger-published head checkpoint,
the command prints `integrity status: UNKNOWN` — the chain verified
locally only, which is not tamper-evidence.

## 5. Where the UNKNOWN default bites (implemented)

- `python3 -m pipeline.falsification verify` on the production log:
  stderr now carries the integrity status line. A clean chain with
  no external checkpoint reads "chain OK" + "integrity status:
  UNKNOWN". Both lines are true; the second one is the load-bearing
  one.
- `wave_reconcile`'s integrity line is local-chain-only by design;
  the ledger anchor verdict lives in the verify path. Neither may be
  quoted as tamper-evidence without a checkpoint.
- Any report, receipt, or doc that calls the log "tamper-evident"
  without a live external checkpoint is dishonest under the policy.
  The honest phrasing is: "hash-chained; integrity UNKNOWN pending
  an out-of-band checkpoint."
- The oob-heads/compute.json copy counts as a checkpoint for the
  manual-consumer protocol (§4) but inherits the same-VM limitation
  its README states — it upgrades the tripwire, it does not close
  R-3.

## 6. The decision Zack needs to make

1. **Pick the store** (A/B/C, or a combination). Nothing here
   creates accounts or moves data — that is his explicit call.
2. **Pick the refresh cadence and the refresher** (parent agent
   after every publish-head? scheduled manual?).
3. Until he picks: integrity status stays UNKNOWN, and every
   tamper-evidence claim stays off. That is the policy working as
   designed, not a gap to fill quietly.
