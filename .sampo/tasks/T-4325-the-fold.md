---
id: T-4325
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-4323, T-5252, T-5253, T-5254, T-5255, T-5256, T-5257, T-5258]
source: user
created: 2026-11-11T16:55:59Z
updated: 2026-11-26T01:50:46Z
parent: T-4235
inferred_deps: [T-4107]
inferred_why: T-4107: named in its request
batched_in: T-6728
---
# The fold
## Raw request
> Milestone m3 of T-4235 (PROGRAMME 4 Work shaping: one request is one unit of work, sized and run as such): The fold. Outcome: the 570 inbox items and 70 queued tasks each have their verdict on one page, a second reader has checked a sample of the 'already built' ones, and under 40 tasks stand alone (T-4107)
## Interpretation
the 570 inbox items and 70 queued tasks each have their verdict on one page, a second reader has checked a sample of the 'already built' ones, and under 40 tasks stand alone (T-4107)
This milestone is part of T-4235's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4325.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the 570 inbox items and 70 queued tasks each have their verdict on one page, a second reader has checked a sample of the 'already built' ones, and under 40 tasks stand alone (T-4107)
- [ ] every open inbox and queue item is listed on sampo fold page with its verdict or unfolded, and a big task or a child of one is shown as placed, never counted standalone — verify with `python3 plugin/tests/run.py test_fold_page test_fold_cli`
- [ ] a second reader samples the built verdicts and records ok or refuted from the CLI, a refuted one going back to stays — verify with `python3 plugin/tests/run.py test_fold_check test_fold_cli`
- [ ] every unfolded item gets a drafted verdict with its reason (a built draft cites a path:line), drafts are accepted in bulk through the ledger's own checks, and a set verdict is never overwritten — verify with `python3 plugin/tests/run.py test_fold_propose`
- [ ] an accepted verdict is carried out once and nothing is lost: joined items become children of their milestone, a merged item is a line on its task, dropped and built ones close with the reason or the proof, and one summary lists every move — verify with `python3 plugin/tests/run.py test_fold_apply`
- [ ] sampo measure standalone-open, fold-unfolded and fold-built-checked read the fold and hold --max and --min — verify with `python3 plugin/tests/run.py test_measure_fold`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4325, then sampo big check T-4325  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:59Z created
- 2026-11-18T21:00:22Z slice: T-5020 Fold ledger and page
- 2026-11-18T21:00:23Z slice: T-5022 Fold second reader
- 2026-11-19T05:20:35Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:13:07Z big expand: f1=T-5252, f2=T-5253, f4=T-5254, f6=T-5255, f3=T-5256, f5=T-5257, f7=T-5258
- 2026-11-19T06:23:29Z expanded by the milestone planner workflow: f1=T-5252 f2=T-5253 f4=T-5254 f6=T-5255 f3=T-5256 f5=T-5257 f7=T-5258; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:46Z batched into T-6728
## Follow-ups captured
## Design
note: the finished milestone is three readings of one ledger: every open inbox and queue item has a verdict on sampo fold page, a sample of the built verdicts carries a second reader's mark, and sampo measure standalone-open is under 40. It is the user's T-4107 (sweep the inbox once) at programme scale; T-4107 itself is folded in when the fold runs.
relied on (in flight, lane): T-5020 plugin/lib/sampo/foldpage.py: the ledger p.dir/fold.json, set_verdict, snapshot(p) with counts and standalone, sampo fold set, page and --json, and the lazy check dispatch
relied on (in flight, lane): T-5022 plugin/lib/sampo/foldcheck.py: cmd_check samples built rows (seeded, 10 percent, at least 3), shows the cited file and line, mark ok or refuted, a refuted row goes back to stays
relied on (in flight, lane): T-4246 plugin/lib/sampo/big.py task_adopt and task_fold: how a joined item becomes a milestone's child, never copied (a folded item is closed with where it went)
relied on (in flight, lane): T-5005 plugin/lib/sampo/measure.py: the MEASURES registry and sampo measure NAME --max --min
relied on (in flight, lane): T-5019 plugin/lib/sampo/steward_dup.py: find(briefs, dup, fold, limit, budget, info) gives duplicate rows over the open briefs (keep the older, fold the newer) by a hashed word and bigram cosine; f3 drafts merged from it instead of writing a second near-duplicate rule
interface: the ledger schema is pinned by T-5020 and T-5022: rows of ID to verdict (joined, merged, dropped, built, stays), to, evidence path:line, why, checked (null, ok, refuted); foldpage.set_verdict is the one writer of a verdict, so its checks hold on every path (built needs evidence, joined and merged need to)
interface: f1 adds foldpage.set_verdicts(p, rows): the checks of set_verdict over many rows with one brief load and one ledger write under the lock, returning each refusal by id; set_verdict becomes its one-row case, so a bulk accept of about a thousand drafts is one write, not a thousand lock and rewrite rounds
interface: f1 owns the fold verb in plugin/lib/sampo/cli.py and foldpage.cmd_fold: actions set, page, check, propose, accept, apply; check takes --n, --seed and --mark ID ok or refuted (foldcheck.cmd_check reads args.n, args.seed, args.mark and args.why; the parser T-5020 adds has only --why of them); propose takes --from FILE; accept takes ids and --only VERDICT; apply takes ids and --dry-run; all take --json
interface: cmd_fold dispatches propose and accept to foldpropose.cmd_propose and cmd_accept, and apply to foldapply.cmd_apply, lazily, printing not built yet while a module is absent (the pattern T-5020 uses for check); f2 to f5 never edit cli.py; the not-built path is tested in process with the module hidden, not by a skip that stops running once the module lands
decision: standalone means loose: an open captured or planned task that is not a big tier (core.is_big), has no meta parent, and has no verdict or the verdict stays; big tasks and children are listed as placed and counted neither standalone nor unfolded (32 XL or GIANT tasks and 39 children are open today; snapshot in foldpage.py of T-5020 counts them all as standalone)
interface: proposals live apart from verdicts in p.dir/fold-proposals.json, ID to verdict, to, evidence, why, source (a reader name or a rule name), because the ledger writer rewrites only its rows; accept promotes proposals through foldpage.set_verdicts; every propose run writes one fold_propose project ledger event
decision: propose calls no model. f2 imports rows a reader already wrote (--from FILE, jsonl with id, a verdict or a to, built_by, evidence, why, model; a to of P4.m3 form resolves through programme 4 Children lines to a milestone id; a built row with built_by and no evidence takes the tracked line under plugin/ or docs/ that names that done task as its evidence, else it is drafted stays with the reason). f3 drafts every item no reader covered, by rule: built when recall.nearest_done finds the done task and that evidence finder finds its line, merged into the older task of a steward_dup duplicate row, joined to the open big task whose title and outcome share the most distinctive words, else stays. A set verdict is never overwritten, and a reader draft is never replaced by a rule draft
decision: apply carries out a verdict once, through existing verbs, and deletes nothing. f4: merged is one step line on the target and the item closed dropped as merged into ID; dropped closes with its why; built closes with already built and the evidence (a refuted row is already back at stays); stays does nothing. f5: joined is big fold for a captured item with no criteria and nothing started, big adopt for a planned, criteria-bearing or lane-holding one (the fold refusal in big.py of T-4246 refuses a planned or started item without --anyway)
decision: nothing is lost: an item whose brief names a lane (18 open ones do today: built or being built, not merged) is never closed or folded (adopt keeps it and its work); a merged or joined row whose target is closed, or a joined row whose target is no open big task (big fold and big adopt take only a big parent), is left in place with the reason; the summary names each milestone whose sampo big check now asks for a folds line for what was folded into it
decision: every applied move is a log line on both briefs and a fold_apply ledger event, so a rerun moves nothing; one summary lists every item that moved and where, and every row left and why (T-4107 done-when)
interface: f6 registers three project readers in measure.py MEASURES, valued in tasks, not minutes: standalone-open (the loose count now), fold-unfolded (open unplaced items with no verdict, created at or before the newest fold_propose event, so a capture after the run is the next sweep and not a miss; the JSON names how many newer ones wait), fold-built-checked (ledger rows a second reader marked, ok or refuted: a refuted row is back at stays but was checked); it uses the project-reader shape if another milestone has landed one (T-4319 c1 plans it), else adds the smallest one, and the measure help in cli.py says each measure unit
decision: the one page the user reads is sampo fold page; the programmes page reads sampo fold --json (an ops step outside the repo)
note: a new module index line in MASTER.md goes in with its docs/map row at the docs step (one line per module, so parallel children never touch the same line); MASTER.md is in no files list, so the parallel children do not read as a clash
note: used and not planned here (other milestones, in flight): T-5011 capture placement verdict (T-4324); T-5019 steward dedupe (T-4315) is used by f3
note: the run itself is operational after the children land, not a child: import the two local models' reading, propose the rest, accept by verdict, sampo fold check a sample of built, apply; the Integration lines read the result on the real project right after the apply (captures arrive daily, so standalone-open is read then; the programme line holds it after)
note: review 2026-11-18: proposals and apply were each split in two (reader import and accept, rule drafts; closes, joins), each half near 250 lines with its tests; under 40 is --max 39, not --max 40; the inbox is 956 captured and 92 planned today
## Breakdown
[f1] Fold verb wiring: check, propose, accept and apply from the CLI; standalone means loose
type: FEATURE
tier: M
files: plugin/lib/sampo/cli.py, plugin/lib/sampo/foldpage.py, plugin/tests/test_fold_cli.py, docs/map/files-lib-2.md
covers: 2, 3
criterion: through the CLI, sampo fold check --n and --seed sample and --mark records ok and refuted, propose, accept and apply reach their modules or say not built yet, set_verdicts writes many rows at once naming each refusal, and a big task or a child is shown placed, never counted standalone or unfolded :: python3 plugin/tests/run.py test_fold_cli test_fold_page test_fold_check
step: red tests through the CLI on a temp project: fold check --n 3 --seed 1, check --mark ID refuted turning the row to stays, a big planned task and a parented task left out of standalone and unfolded and shown as placed, set_verdicts with one bad row writing the good ones and naming the bad, propose and apply printing not built yet with the module hidden in process
step: the parser flags and lazy dispatch in cli.py and foldpage.cmd_fold; set_verdicts with set_verdict as its one-row case; snapshot marks big and parented tasks placed; the fmfoldpage row in docs/map/files-lib-2.md

[f2] Fold proposals: a reader file imported, drafts accepted in bulk
type: FEATURE
tier: M
files: plugin/lib/sampo/foldpropose.py, plugin/lib/fmfoldpropose.py, plugin/tests/test_fold_propose.py, docs/map/files-lib-5.md
after: f1
covers: 4
criterion: sampo fold propose --from FILE imports reader rows into fold-proposals.json with their source, a P4.m3 to resolving to its milestone and a built row taking the tracked path:line that names its done task, refuses a malformed row by its line number, never proposes over a set verdict and writes a fold_propose event; accept with ids or --only VERDICT promotes drafts through set_verdicts, reports each refusal and keeps a refused draft :: python3 plugin/tests/run.py test_fold_propose
step: red tests on a temp project with seeded briefs: a reader jsonl with a P4.m3 to, bare ids, a built_by with and without a tracked line naming it, a malformed line, an item already set; accept --only built, a refused draft kept
step: foldpropose.py with the import, the evidence finder, fold-proposals.json under the lock, cmd_propose and cmd_accept; its shim and its row in docs/map/files-lib-5.md

[f3] Fold rule drafts: built, merged, joined or stays for every item no reader ruled on
type: FEATURE
tier: M
files: plugin/lib/sampo/foldpropose.py, plugin/tests/test_fold_propose.py, docs/map/files-lib-5.md
after: f2
covers: 4
criterion: sampo fold propose drafts every open unplaced item with no verdict and no reader draft, by rule and no model: built when recall.nearest_done names a done task a tracked line cites (that path:line is the evidence), merged into the older task of a steward_dup duplicate row, joined to the open big task sharing the most distinctive words, else stays, each with its reason and rule; a reader draft is never replaced and a partial steward_dup answer is said :: python3 plugin/tests/run.py test_fold_propose
step: red tests on a temp project with seeded briefs: a done task named in a tracked file, two near duplicate open tasks, a milestone with a matching item, an item with no match, a reader draft left as it was
step: the rule in foldpropose.py over recall.nearest_done, steward_dup.find with the limit and budget every open task needs, and the milestone word overlap; update the row in docs/map/files-lib-5.md

[f4] Fold apply: merged, dropped and built carried out once, nothing lost
type: FEATURE
tier: M
files: plugin/lib/sampo/foldapply.py, plugin/lib/fmfoldapply.py, plugin/tests/test_fold_apply.py, docs/map/files-lib-6.md
after: f1
covers: 5
criterion: sampo fold apply gives a merged item's target a step line and closes the item dropped as merged into ID, closes dropped and built items with the reason or the evidence, does nothing for stays, leaves an item whose brief names a lane and a row whose target is closed with the reason, deletes no brief, moves nothing on a rerun and prints one summary of every move and every row left; --dry-run changes nothing :: python3 plugin/tests/run.py test_fold_apply
step: red tests on a temp project: one row each of merged, dropped, built and stays, a refuted built row now stays, a lane-holding item, a closed target, a rerun, --dry-run
step: foldapply.py with cmd_apply over the drop path, log lines on both briefs and fold_apply events, and the summary; a joined row is left and named until the joins land; its shim and its row in docs/map/files-lib-6.md

[f5] Fold apply joins: a joined item becomes its milestone's folded item or child
type: FEATURE
tier: M
files: plugin/lib/sampo/foldapply.py, plugin/tests/test_fold_apply.py, docs/map/files-lib-6.md
after: f4
covers: 5
criterion: sampo fold apply folds a joined captured item with no criteria into its milestone through big fold, adopts a planned, criteria-bearing or lane-holding one through big adopt, leaves a joined row whose target is no open big task with the reason, names in the summary each milestone whose big check now asks for a folds line, and moves nothing on a rerun :: python3 plugin/tests/run.py test_fold_apply
step: red tests on a temp project: a captured and a planned joined item, a captured item with criteria, a lane-holding item, a target that is an M task, a closed milestone, a rerun, --dry-run
step: the joined path in foldapply.py over big.task_fold and big.task_adopt; update the row in docs/map/files-lib-6.md

[f6] Fold measures: standalone-open, fold-unfolded and fold-built-checked
type: FEATURE
tier: M
files: plugin/lib/sampo/measure.py, plugin/lib/sampo/cli.py, plugin/tests/test_measure_fold.py, docs/map/files-lib-3.md
after: f1
covers: 6
criterion: sampo measure standalone-open, fold-unfolded and fold-built-checked print counts in tasks from the fold snapshot and exit 1 past --max or under --min; a placed task never counts; fold-unfolded counts only items made at or before the newest fold_propose event and names the newer ones; fold-built-checked counts ok and refuted marks; the lane measures still read minutes :: python3 plugin/tests/run.py test_measure_fold test_measure
step: red tests on a temp project with a seeded ledger: the three counts, both bounds, a big task and a child left out, a capture after the propose event, a refuted mark counted
step: register the three as project readers in MEASURES; the measure help in cli.py names each unit; update the fmmeasure row in docs/map/files-lib-3.md

[f7] The fold end to end on a seeded project
type: FEATURE
tier: S
files: plugin/tests/test_fold_whole.py
after: f3, f5, f6
covers: 1
criterion: on a seeded project a reader file and the rule propose, accept sets the verdicts, check marks a sample of built, apply moves the items, the page lists every item with its verdict or as placed, fold-unfolded is 0 and standalone-open passes its bound :: python3 plugin/tests/run.py test_fold_whole
step: one test module driving the CLI through propose, accept, check, apply, page and measure on a temp project, asserting the shared ledger and proposals schema end to end
## Integration
criterion: the fold's parts agree on one seeded project, the ledger and proposals schema end to end :: python3 plugin/tests/run.py test_fold_page test_fold_check test_fold_cli test_fold_propose test_fold_apply test_measure_fold test_fold_whole
criterion: every open inbox and queue item on the real project has a verdict :: sampo measure fold-unfolded --max 0
criterion: a second reader has marked a sample of the built verdicts :: sampo measure fold-built-checked --min 3
criterion: under 40 tasks stand alone :: sampo measure standalone-open --max 39
covers: 1
## Children
f1 → T-5252  Fold verb wiring: check, propose, accept and apply from the…  (block 3bb534a4)
f2 → T-5253  Fold proposals: a reader file imported, drafts accepted in …  (block 9726a420)
f4 → T-5254  Fold apply: merged, dropped and built carried out once, not…  (block 3294954c)
f6 → T-5255  Fold measures: standalone-open, fold-unfolded and fold-buil…  (block fb3bd971)
f3 → T-5256  Fold rule drafts: built, merged, joined or stays for every …  (block b34622d7)
f5 → T-5257  Fold apply joins: a joined item becomes its milestone's fol…  (block bd75b2ba)
f7 → T-5258  The fold end to end on a seeded project  (block b44355c7)
