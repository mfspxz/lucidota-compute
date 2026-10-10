# J-008 / J-012 — best-effort tripwires with a fixed complexity budget

**Decision, not code (Zack's doctrine, RIGOR-AUDIT.md R-5).**
Status: SEALED 2026-10-10. This is a budget decision; it needs no
further waves, only enforcement.

## The declaration

**J-008 (rogue-worker strip) and J-012 (governor denylist) are
best-effort tripwires, not closable classes.** Each holds the exact
prior attack and falls to the next variant class. The evidence:

- J-008 strip: waves 5 → 6 → 10 → 19 → 21 → 23 → 25. Every fix got
  ALL-GREEN proofs and was bypassed the next wave (position →
  morphology → frames → 2nd-person modals → simple pasts). The
  cycle-51 guard INTRODUCED the 2nd-person-modal hole. The stripper
  is now a bigger attack surface than the thing it strips.
- J-012 denylist: waves 6/10/12/14/16/18 added shapes (paraphrase,
  homoglyph, leet, invisible chars); residuals `!`/`i` and `rn`/`m`
  are admitted genuine false positives, and a single `!` for `i`
  defeats every trigger shape on both scan paths. Infinite paraphrase
  space, finite list.

## The fixed budget

**No more signature-expansion waves.** The complexity budget is
frozen at the current implementation. A new J-008/J-012 variant
bypass is filed in the defect register (the re-attack cycle keeps
running — it is load-bearing) and the ledger mirrors it
(`kind=claim-supersede`), but no batch expands the strip list or the
denylist in response. The tripwires stay exactly as good as they
are: cheap, honest, and known-incomplete.

## Where the effort goes instead

The structural answers the corpus already names and nobody has built
(RIGOR-AUDIT.md fix #5):

1. **Independent verification sampling** — spot re-execution of
   sealed units via an independent provider/prompt (autopsy §6.1;
   DRIVER.md's "honest fix direction"). This is truth-checking, not
   vocabulary-matching.
2. **Provider-side usage reconciliation** — reconcile the internal
   run log against the provider's own usage records (autopsy §6.3,
   "mostly plumbing"). A worker that lies about what it called gets
   caught by the bill.
3. **Byte-level artifact framing** — empty/truncated provider outputs
   fail checks instead of sealing green (autopsy §6.5; RFC §5's ~40%
   DeepSeek empty rate).

## No appearance integrations

**No cosign/Rekor/standards integrations for appearance.** The
adoption sprint shipped the unsigned half of a signing story
(unsigned in-toto export, a `signature_scheme` string with no keys)
and queued the hard half — standards-adjacent packaging with zero
added verification power (R-8). That pattern is banned: any
standards-integration work must add real verification power — a
signature with a real key, an anchor with a real consumer, a warn
with a real gate — or it does not land. Unsigned "provenance" that
invites misreading is worse than no provenance export at all; the
policy gate (`rigor_policy.yaml` artifacts) now requires
`unsigned_disclosed=true` on any unsigned export. If signing happens,
it happens with Zack's approval and the full story (key → signature
→ Rekor anchor → verification path), never the export half alone.
