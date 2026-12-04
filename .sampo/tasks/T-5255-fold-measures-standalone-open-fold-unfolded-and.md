---
id: T-5255
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/measure.py, plugin/lib/sampo/cli.py, plugin/tests/test_measure_fold.py, docs/map/files-lib-3.md]
depends_on: [T-5252, T-5005, T-5020, T-5235]
source: user
created: 2026-11-19T06:13:07Z
updated: 2026-11-26T01:51:18Z
parent: T-4325
big_key: f6
big_sig: fb3bd971
harness_plan: big
batched_in: T-6789
---
# Fold measures: standalone-open, fold-unfolded and fold-built-checked
## Raw request
> Child f6 of T-4325 (The fold): Fold measures: standalone-open, fold-unfolded and fold-built-checked
## Interpretation
T-4325's Design, the interfaces this child touches:
- relied on (in flight, lane): T-5005 plugin/lib/sampo/measure.py: the MEASURES registry and sampo measure NAME --max --min
- interface: f1 owns the fold verb in plugin/lib/sampo/cli.py and foldpage.cmd_fold: actions set, page, check, propose, accept, apply; check takes --n, --seed and --mark ID ok or refuted (foldcheck.cmd_check reads args.n, args.seed, args.mark and args.why; the parser T-5020 adds has only --why of them); propose takes --from FILE; accept takes ids and --only VERDICT; apply takes ids and --dry-run; all take --json
- interface: cmd_fold dispatches propose and accept to foldpropose.cmd_propose and cmd_accept, and apply to foldapply.cmd_apply, lazily, printing not built yet while a module is absent (the pattern T-5020 uses for check); f2 to f5 never edit cli.py; the not-built path is tested in process with the module hidden, not by a skip that stops running once the module lands
- interface: f6 registers three project readers in measure.py MEASURES, valued in tasks, not minutes: standalone-open (the loose count now), fold-unfolded (open unplaced items with no verdict, created at or before the newest fold_propose event, so a capture after the run is the next sweep and not a miss; the JSON names how many newer ones wait), fold-built-checked (ledger rows a second reader marked, ok or refuted: a refuted row is back at stays but was checked); it uses the project-reader shape if another milestone has landed one (T-4319 c1 plans it), else adds the smallest one, and the measure help in cli.py says each measure unit
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo measure standalone-open, fold-unfolded and fold-built-checked print counts in tasks from the fold snapshot and exit 1 past --max or under --min; a placed task never counts; fold-unfolded counts only items made at or before the newest fold_propose event and names the newer ones; fold-built-checked counts ok and refuted marks; the lane measures still read minutes — verify with `python3 plugin/tests/run.py test_measure_fold test_measure`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] red tests on a temp project with a seeded ledger: the three counts, both bounds, a big task and a child left out, a capture after the propose event, a refuted mark counted  <- CURRENT
2. [ ] register the three as project readers in MEASURES; the measure help in cli.py names each unit; update the fmmeasure row in docs/map/files-lib-3.md
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:07Z created
- 2026-11-19T06:19:42Z set depends_on=['T-5252', 'T-5005', 'T-5020', 'T-5235']
- 2026-11-26T01:51:18Z batched into T-6789
## Follow-ups captured
