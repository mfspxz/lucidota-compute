# Compute Merge Protocol

**Rule: nothing reaches `main` except through `merge.py`.** No direct commits
to `main`, no merges by vibes. A branch is merged only when all six gates are
green; otherwise the merge is refused loudly and nothing changes.

## Branch-per-builder

- Cut from `main`: `git checkout -b war-<task> main`
- One task = one branch = one ownership set (registered in `merge.py`
  `OWNERSHIP`). New tasks must register before their first merge.
- `main` is the integrator's. Builders never commit to it directly.
- No remotes; merges are local. History is append-only.

## File ownership

- A branch may modify **only** files in its `OWNERSHIP` set.
- `falsification.jsonl` is append-only for every task (the hash chain, not an
  ownership rule, is what protects it — gate G4 verifies the chain).
- Everything else is integrator-owned. Touching it fails G3.

## The six gates (`python3 merge.py check war-<task>`)

| Gate | What it proves |
|------|----------------|
| G1 naming | branch is `war-<task>`, exists, and is registered |
| G2 tests | **full** test suite passes at the branch tip (disposable worktree, nothing touches your checkout) |
| G3 ownership | diff vs `main` touches only owned files (+ append-only ledger) |
| G4 ledger | `falsification.jsonl` hash chain verifies at the branch tip **and** at the trial-merge result (a textually clean merge can still break the chain) |
| G5 conflicts | `git merge-tree` vs `main` shows zero conflicts |
| G6 freshness | branch contains the current `main` tip |

## Workflow

```bash
git checkout -b war-<task> main
# ... work, commit, file falsifications via court.record_falsification ...
python3 merge.py check war-<task>   # pre-flight; fix refusals
python3 merge.py merge war-<task>   # integrator: gates + merge --no-ff
```

## When refused

The refusal names the gate, the reason, and the fix. Typical loop: rebase
onto `main` (`G6`/`G5`), fix failing suites (`G2`), move out-of-scope files
to the owning task's branch (`G3`), repair don't rewrite the chain (`G4`).
Re-run `check` until green, then `merge`.
