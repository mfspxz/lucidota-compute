# NIM-296 C1 rows 80-86,103-105,107-125 — adjudication receipt (2026-12-24, NO NIM fired)

## Seed permutation (applies to all 36 assigned C1 slots)
`seed_nim296_c1.py` seeded prompt Pnnn into ledger C1-Rnnn, but nim-296
prompt titles are permuted vs rows (P103=Row15, P015=Row42, P120=Row28,
P291=Row80, P203=Row103, P132=Row108, P197=Row27, P049=Row114,
P050=Row124). Seeded attribution DISPROVEN for every assigned slot;
adjudication used the TRUE row output (title `Row N`) vs local source.
Canonical round2 C1 calls remain firing lane's; no firing here.

## Probe
`probe_c1_rows81_125.py` 42/42 PASS offline (mutation controls included).
`probe_rows103_104_106.py` 22/22 PASS (existing, commit 08a5216, not redone;
C1-R103/R104 reuse it — same model/blocker as C2).

## Per row
- 80 leadtime_analytics (P291): integrated. absurd-leadtime/tests/nim296_c1_row80.rs
  sha256 27c465d1…; cargo test offline -j1 1 passed. Percentile p is
  percent 0..100 clamped (fraction assumption DISPROVEN by first run).
  absurd-leadtime is non-git; receipt commit here carries custody.
- 81 deterministic_claim_checker (P180 BLOCKED): integrated. engine.ts
  exists sha256 15b3bd22…; node type-strip import: supported vs
  1999-mutation conflict. evidence-desk-v03 non-git.
- 82 text_comparison_lenses (P181 BLOCKED): integrated-blocker-receipt.
  sota.ts/wink.ts present (source-absent DISPROVEN) but node_modules
  absent; blocker = install deps (network) then vitest run.
- 83-86 manualforge (P247/P248/P075/P131): integrated, manualforge
  commit 423d0e3, tests/nim296_c1_rows83_86.rs 3 passed offline.
  Row86 "no cmd_clauses" DISPROVEN (exists+runs); row85 unsigned
  verify refused.
- 103 nano-omni (P203), 105 gemma-4-31b (P205), 107 glm-5.3-flash (P207):
  integrated-blocker-receipt. Matrix+register (+worker ref 105/107)
  verified; blocker = authorized NIM serving probe + served-model
  attestation (firing lane owns; this lane forbidden to fire).
  104 super-vl (P204): same blocker, existing receipt/probe 08a5216.
- 108-113 ATLAS/BEACON/CINDER/DUNE/FABLE/EMBER v1 RETIRED (P132-136,P292):
  integrated-blocker-receipt (retire). Source in little-people/v1-rejected/
  + v2 TEARDOWN-RECEIPT.md; blocker = Zack un-retire decision to reopen.
- 114 GATE (P049), 115 KEEPER (P272), 116 SCOUT (P273), 117 HERALD (P274),
  118 FORGE (P244), 119 TIDE (P275): integrated (source-verified).
  little-people/v2/{gate,keeper,scout,herald,forge,tide} all present —
  linkage EXTERNAL-NO-LOCAL-SOURCE DISPROVEN for 116/117/119.
  herald/forge app.py py_compile ok. Live deploy status UNKNOWN (not probed,
  no external calls).
- 120 PALANTOUR repomix (P276 BLOCKED): integrated-blocker-receipt.
  palantour-read/REPOMIX-READ-2026-11-20.md present; pack itself not in
  custody; blocker = recover/hash-pin repomix pack.
- 121 Wreck (P277): integrated (source-verified). wreck live repo
  HEAD 821438df77d76a9a3b58da1ccea108cdde533804 at probe time.
- 122 PALANTOUR crates gis (P123 BLOCKED): integrated (source-verified).
  gis/crates 18 crates present.
- 123 pt-core (P099), 124 pt-ledger (P050), 125 pt-absurd (P278):
  integrated-blocker-receipt (custody). No crate in gis/crates, no
  top-level dir; only repomix-paste mention; blocker = recover/hash-pin
  PALANTOUR pt-* source tree.

Rows 15-17,25-28 organelles: commit 796b352, 7 test files, 11 passed
offline -j1 (see ledger artifacts). Row27 true output P197 exists
(completed after seed), integrated not blocker.
