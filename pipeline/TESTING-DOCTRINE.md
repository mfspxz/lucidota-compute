# TESTING DOCTRINE — pipeline tests (RIGOR R-7, 2026-10-10)

Two kinds of tests live in this directory. They are not the same, and
they must never be confused.

## Property tests — security invariants, no implementation terms

A property test states what must hold **without naming the mechanism**.
Example shape: "a tampered global is never attested clean", "a rewritten
tail never verifies". If the implementation changes (new fingerprint,
new anchor), a property test's expectation does NOT change — the
property is either still true or the fix is wrong.

**Rule: never rewrite a property test's expectation to match new
behavior without adversarial sign-off (a red-team wave signs off on
the new behavior, or the expectation change is itself a recorded
finding with evidence).** The batch-21 knock-on rewrote ph_cycle48/53
expectations to match cycle-58 globals fingerprinting and missed
ph_cycle52 — the test suite became a tautology guard. That is the
failure this rule exists to prevent.

## Change-detection tests — explicitly labeled

A change-detection test pins current behavior so refactors surface
knock-ons. It is allowed — required, even — to change when the code
changes. But it must be **labeled as such**: the test docstring says
"change-detection: pins <behavior>; update freely on behavior change"
and it must never be cited as a security proof.

## Classification of the current suite (2026-10-10)

- `ph_cycle*_test.py` red-team cycle tests: MIXED. The wave that wrote
  each test classified its own tests ad hoc; batch-21's knock-on
  (cycle58) rewrote ph_cycle48/53 as change-detectors while
  ph_cycle52 kept a stale property expectation. Per-batch audit of
  this classification is queued (R-4-style triage).
- `falsification_test.py`, `adopt_*_test.py`, `checks_test.py`:
  mostly change-detection + mechanism tests; a few property tests
  (forgery replays in falsification_test.py are property tests:
  "a forged prefix never verifies clean" names no mechanism).

New tests must declare their class in the docstring: `PROPERTY` or
`CHANGE-DETECTION`.
