# T-3010 live arm: verifier-guided search on gemma 12B (s8-049)

Run 2026-11-17 on lane commit 84efcebfb (the round-3 edits landed in the tree between the two arms, so the second
arm's summary line uses the newer gap rule). `sampo exam run s8-049 --agent smith --model gpu-gemma12-32k --search N
--limit 3 --timeout 15`, the same three goal scenarios for both arms (goal-c-1764a8, goal-python-14283a,
goal-rust-ea4f63).

| arm | fixed | rate | calls per fix | wall (s) |
|---|---|---|---|---|
| search 1 (smith-s1) | 4/12 | 33% | 65.5 | 167 |
| search 4 (smith-s4) | 2/12 | 17% | 108.5 | 107 |
| frontier first try (foreman, Sonnet; 12 scenarios, not the same 3) | 40/48 | 83% | | n/a |

## Reading

- No gain is shown. At n = 3 the 4/12 vs 2/12 difference is within the model's own run-to-run spread.
- The search hardly ran. Only goal-python-14283a journals candidates in the search-4 arm. In the other two
  scenarios the model spent all 64 turns (--max-steps) before it reached a step whose check runs, so no candidates
  were drawn. goal-c-1764a8 ended "the model used all 64 turns before step:2". The arms therefore mostly measure the
  plain model twice.
- The gap to the frontier is about 50 points on these goals: search on checkable steps can't close it while the
  model fails before any check exists.

## What would make the search count

- Trigger it where the small model actually fails: on a failing check of any step, and when half the turn budget
  is gone without a green check, rather than only on steps that declare a check up front.
- Run the comparison on the frontier's own 12 scenarios (`--limit 12`), so the gap has the same set on both sides.
