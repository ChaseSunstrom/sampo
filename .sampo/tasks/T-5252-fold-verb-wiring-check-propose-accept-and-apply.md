---
id: T-5252
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/foldpage.py, plugin/tests/test_fold_cli.py, docs/map/files-lib-2.md]
depends_on: [T-5020, T-5022, T-5250]
source: user
created: 2026-11-19T06:13:06Z
updated: 2026-11-26T01:51:18Z
parent: T-4325
big_key: f1
big_sig: 3bb534a4
harness_plan: big
batched_in: T-6789
---
# Fold verb wiring: check, propose, accept and apply from the CLI; standalone means loose
## Raw request
> Child f1 of T-4325 (The fold): Fold verb wiring: check, propose, accept and apply from the CLI; standalone means loose
## Interpretation
T-4325's Design, the interfaces this child touches:
- relied on (in flight, lane): T-5020 plugin/lib/sampo/foldpage.py: the ledger p.dir/fold.json, set_verdict, snapshot(p) with counts and standalone, sampo fold set, page and --json, and the lazy check dispatch
- interface: f1 owns the fold verb in plugin/lib/sampo/cli.py and foldpage.cmd_fold: actions set, page, check, propose, accept, apply; check takes --n, --seed and --mark ID ok or refuted (foldcheck.cmd_check reads args.n, args.seed, args.mark and args.why; the parser T-5020 adds has only --why of them); propose takes --from FILE; accept takes ids and --only VERDICT; apply takes ids and --dry-run; all take --json
- interface: cmd_fold dispatches propose and accept to foldpropose.cmd_propose and cmd_accept, and apply to foldapply.cmd_apply, lazily, printing not built yet while a module is absent (the pattern T-5020 uses for check); f2 to f5 never edit cli.py; the not-built path is tested in process with the module hidden, not by a skip that stops running once the module lands
- decision: standalone means loose: an open captured or planned task that is not a big tier (core.is_big), has no meta parent, and has no verdict or the verdict stays; big tasks and children are listed as placed and counted neither standalone nor unfolded (32 XL or GIANT tasks and 39 children are open today; snapshot in foldpage.py of T-5020 counts them all as standalone)
- interface: f6 registers three project readers in measure.py MEASURES, valued in tasks, not minutes: standalone-open (the loose count now), fold-unfolded (open unplaced items with no verdict, created at or before the newest fold_propose event, so a capture after the run is the next sweep and not a miss; the JSON names how many newer ones wait), fold-built-checked (ledger rows a second reader marked, ok or refuted: a refuted row is back at stays but was checked); it uses the project-reader shape if another milestone has landed one (T-4319 c1 plans it), else adds the smallest one, and the measure help in cli.py says each measure unit
## Assumptions (confidence)
## Acceptance criteria
- [ ] through the CLI, sampo fold check --n and --seed sample and --mark records ok and refuted, propose, accept and apply reach their modules or say not built yet, set_verdicts writes many rows at once naming each refusal, and a big task or a child is shown placed, never counted standalone or unfolded — verify with `python3 plugin/tests/run.py test_fold_cli test_fold_page test_fold_check`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] red tests through the CLI on a temp project: fold check --n 3 --seed 1, check --mark ID refuted turning the row to stays, a big planned task and a parented task left out of standalone and unfolded and shown as placed, set_verdicts with one bad row writing the good ones and naming the bad, propose and apply printing not built yet with the module hidden in process  <- CURRENT
2. [ ] the parser flags and lazy dispatch in cli.py and foldpage.cmd_fold; set_verdicts with set_verdict as its one-row case; snapshot marks big and parented tasks placed; the fmfoldpage row in docs/map/files-lib-2.md
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:06Z created
- 2026-11-19T06:19:41Z set depends_on=['T-5020', 'T-5022', 'T-5250']
- 2026-11-26T01:51:18Z batched into T-6789
## Follow-ups captured
