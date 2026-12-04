---
id: T-4230
type: SECURITY
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T10:13:17Z
updated: 2026-11-11T10:29:09Z
base: bcacd903b89cff385837e9c1b107b87380d12586
base_tree: 55f4f5ef1616f175d7ed82c31632a8d1eb6316d3
predict_minutes: 5
predict_attempts: 1
plan0_at: 2026-11-11T10:13:18Z
plan0_scope: []
verified: strong
---
# SECURITY: a concern's number proof runs a command the guard never reads (sampo concerns show ID --proof 'num:N via CMD'): the guard treats it like a verify
## Raw request
> SECURITY: a concern's number proof runs a command the guard never reads (sampo concerns show ID --proof 'num:N via CMD'): the guard treats it like a verify
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the guard reads the command of a concerns number proof and still passes harmless ones — verify with `python3 plugin/tests/run.py test_guard -k commands_fm_runs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red rows in test_guard's table
2. [x] fmguard._fm_stored reads --proof num:… via CMD; --proof is a valued option
## Resume here
## Docs impact
none: guard internals
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_guard -k commands_fm_runs` → ✗ exit 1 · Ran 1 tests in 53.7s (1 jobs, 16 at a time; slowest: PluginChanges 0s; cpu 0.8 s) / FAILED (1 classes: test_guard.PluginChanges) [ran] [tree 42ff996d05a3] [world c30dcdb9a4] (2026-11-11T10:14:20Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k commands_fm_runs` → exit 0 · Ran 1 tests in 5.1s (1 jobs, 16 at a time; slowest: PluginChanges 0s; cpu 0.7 s) / OK [ran] [tree 6e961d2ab204] [world c30dcdb9a4] (2026-11-11T10:15:27Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k commands_fm_runs` → exit 0 · reused: the same command passed on this tree and world at 2026-11-11T10:15:27Z [ran] [tree 6e961d2ab204] [world c30dcdb9a4] (2026-11-11T10:15:31Z)
- (audit adversary) `found reading T-4200's proof checks for its adversary audit: the real guard allowed 'sampo concerns show ID --proof "num:1 via rm -rf <dir>"' and refused the same command as a verify; five table rows red then green; the real guard now refuses the destructive shape and allows a harmless count` → tried upper case and spaces around num, the = spelling, a publish command; each is read; url and git proofs run no command of the user's [tree 6e961d2ab204] (2026-11-11T10:15:31Z)
- (audit self) `found reading T-4200's proof checks for its adversary audit: the real guard allowed 'sampo concerns show ID --proof "num:1 via rm -rf <dir>"' and refused the same command as a verify; five table rows red then green; the real guard now refuses the destructive shape and allows a harmless count` → no findings [tree 6e961d2ab204] (2026-11-11T10:15:31Z)
## Log
- 2026-11-11T10:13:17Z created
- 2026-11-11T10:13:18Z focused
- 2026-11-11T10:13:18Z predicted from its closes: 5 min, 1 attempt(s)
- 2026-11-11T10:29:02Z done
- 2026-11-11T10:29:09Z committed ef8a159b1 (2 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4189 [FEATURE M, planned, 4 steps] FEATURE!: a repeated report means the cause model is wrong (part of the concerns…
- T-4188 [FEATURE L, planned, 4 steps] FEATURE!: the user's side of the state: a concerns ledger that orders the work (from…
- T-4200 [FEATURE M, active, 3 steps] FEATURE: concerns ledger (T-4188 part A): concerns folded from the steer meter's rows,…
- decision 2026-11-03: [outward] [cites: user steer 2026-11-03: picked 1 Kirjokansi, then 'I like both 1 and 2'] Sampo's look is Kirjokansi fused with Ilmarinen's forge: t…
## Why not caught
the guard's list of options that carry a command is by hand: a new verb that runs its argument (T-4200's --proof) was not on it, and no test asks 'which sampo options reach subprocess'; captured as a follow-up
## Lessons
- a new sampo option that runs its value must be added to fmguard._fm_stored in the same change
## Plan gaps
- failed first: step 1 red rows in test_guard's table
## Files touched
- plugin/tests/test_guard.py
- plugin/lib/fmguard.py
