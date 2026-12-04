---
id: T-8640
type: FIX
tier: L
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T06:04:51Z
updated: 2026-12-03T19:11:05Z
asked: verbatim
rival_at: 2026-12-03T19:09:47Z
---
# Lessons and playbooks are measured and pruned: each one shown is scored against…
## Raw request
> FIX: Lessons and playbooks are measured and pruned: each one shown is scored against outcomes, and the ones that change nothing are reworked or removed
>   One-shot rate with a lesson shown 33.7% vs 36.3% without (no measurable effect); playbook ship-to-main steps followed 83 of 304.
>   Cause: lessons and playbook steps are served by match, never scored; nothing reads whether the task that saw one went one-shot.
>   Fix: record which lessons and playbook steps each task saw; a weekly score per item (one-shot rate, rounds, refusals with vs without); prune or rewrite the bottom ones; steps nobody follows become mechanical checks or are removed.
>   Overlaps: T-5727.
> CONTEXT: The user asked on 2026-11-29: "And not just failures, but everything, why things took so long, weren't caught, or done quicker, and for cheaper, etc." Mined: the ledger since 2026-11-22 for time (where task hours go), cost (every recorded USD row), escapes (defects a later task found) and rework (repeat rounds, refusals, edits after start). Classes already covered by open tasks got data notes there; the items below are the classes no open task covers. Fix the class, not the instance.
> DONE-WHEN: sampo lessons score prints each lesson's with/without one-shot rate and flags the ones with no effect :: python3 plugin/tests/run.py test_playbook_use test_playbook_evals
## Interpretation
Reading 1 (chosen): close the loop on what Sampo teaches its sessions. Record, per working task, which finished-task lessons (focus recall and edit tripwires) and which playbook steps it was shown; score every lesson by the first-pass rate of the tasks that saw it against those that did not (plus review rounds and refusals), score every playbook step by how often the tasks that loaded its book followed it; flag the items with no effect, and let the bottom ones be reworded, retired (the existing retire list) or, for steps nobody follows, turned into a mechanical check or removed. A new `sampo lessons score` verb prints it; a weekly record keeps the history. Reading 2 (ruled out): only print the existing recall --lessons counters differently, because that table counts how often a lesson's own task was shown and never compares outcomes, which is the gap the request names (33.7% with vs 36.3% without). Reading 3 (ruled out): auto-rewrite lessons with a model in this task, because rewriting needs a measured bottom list first; this task ends at flagged candidates, retire and step removal proposals.
## Assumptions (confidence)
## Acceptance criteria
- [ ] lessons seen are recorded per viewing task, for focus recall and for edit tripwires (the tripwire event gains the viewing task), and a task shown nothing is a no-lesson task — verify with `python3 plugin/tests/run.py test_lesson_score -k Seen`
- [ ] sampo lessons score prints each lesson's one-shot rate with it shown and without it, the gap, review rounds, and flags the ones with no measurable effect, and calls an item with fewer than the minimum views too few to judge (never flagged) — verify with `python3 plugin/tests/run.py test_lesson_score -k Score`
- [ ] playbook steps are scored: playbook_use events carry which steps were followed, and the score lists each step's follow rate over the tasks that loaded its book and flags steps followed in under a fifth of at least 20 loads as candidates for a mechanical check or removal — verify with `python3 plugin/tests/run.py test_lesson_score -k Steps`
- [ ] sampo lessons score --retire-flagged retires only flagged lessons through the existing retire list with a why naming the rates, leaves too-few-to-judge ones, and is undone by the existing un-retire path; a weekly record event keeps each week's score so a trend is readable — verify with `python3 plugin/tests/run.py test_lesson_score -k Prune`
- [ ] the verb is listed in help and the verb-docs inventory, and the existing playbook tests still pass — verify with `python3 plugin/tests/run.py test_lesson_score test_playbook_use test_playbook_evals test_help`
- [ ] the bottom flagged lessons are listed with a rewrite-or-retire proposal (the lesson text, its rates and the tasks it recurred in), so a flagged lesson is reworded or removed, not just counted — verify with `python3 plugin/tests/run.py test_lesson_score -k Rewrite`
## Non-goals
## Approach (options → choice → why)
Option 1: new module lessonscore.py, with a viewer-keyed seen record (lesson_shown events gain the viewing task: log_shown already has it, the edit tripwire event in hooks.py names only the lesson's task, so it gains a viewer field), a pure scoring function over (seen sets, first-finish map, review rounds, refusals), a `sampo lessons score [--json] [--min-n N] [--retire-flagged]` verb, and per-step follow rates folded in from playbook_use events extended with per-step flags; likely outcome: small, testable, reuses outcomes._first_finish, lanes.rounds_all, retired_lessons and playbooks.score. Option 2: use-what-exists: extend recall --lessons with a with/without column and playbooks --unused with step rates; likely outcome: no new verb, but recall.py and playbooks.py grow further and the spec asks for the sampo lessons score verb by name. Option 3: do-less: only add the viewer field and a read-only report with no pruning or weekly record; fails if the with/without table is read but nothing ever retires or removes an item, which is the stated cure. Option 4: score by the escapes each lesson prevents (T-8623 note) with a model judging relevance; fails if scoring needs a model call per lesson per week (cost) and the 3198 lessons mostly have under 5 views, so the signal is noise: do it as a later refinement once counts exist. Choice 1 (70%): measured, cheap (ledger reads only, no model), and the prune step reuses the existing retire path; low-count items are reported as too few to judge, never retired.
## Risks and rollback
Risk: a lesson with few views is retired on noise; mitigated by a minimum-views floor (too few to judge is never flagged) and propose-first (--retire-flagged is an explicit flag). Risk: the tripwire event gains a field and old rows lack it; readers treat a missing viewer as unknown and skip that row. Risk: the weekly record adds ledger rows; one event per week. Rollback: retire is reversible through the existing retired_lessons list; the verb and module are additive, revert the merge commit.
## Execution prompt
## Steps
1. [ ] Red tests first in plugin/tests/test_lesson_score.py: seen record for focus and tripwire (viewer field), with/without scoring on a fixture ledger (known one-shot map), too-few-views rule, step follow-rate flag, retire-flagged and weekly record.  <- CURRENT
2. [ ] Add the viewer field to the tripwire lesson_shown event in hooks.py (act.id) and a seen_by reader in recall.py that returns {viewing task: set of lesson ids} from both event shapes.
3. [ ] Create plugin/lib/sampo/lessonscore.py: score(p) joins seen sets with outcomes._first_finish, lanes.rounds_all and refusals; per lesson the with/without first-pass rate, rounds, gap, n, and a no-effect flag; per playbook step the follow rate from playbook_use events (extend playbooks.record_use to store the followed step numbers).
4. [ ] Register the sampo lessons verb (score, --json, --min-n, --retire-flagged, --record) in cli.py with help and a verb-docs entry; --retire-flagged calls recall's retire path; --record writes one weekly lesson_score ledger event, called from the weekly digest so no new timer is needed.
5. [ ] Run the criteria, the help/inventory tests and the playbook tests; run sampo lessons score on the live ledger, read the real output, and note the real with/without rates in the task.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T06:04:51Z created
- 2026-11-30T06:41:00Z data: a shown lesson makes no measurable first-pass difference (33.7% with vs 36.3% without, one-shot 34.6% over 676 lane tasks); score each lesson by the escapes it prevents, retire the rest (brainstorm T-8623)
- 2026-12-03T19:11:05Z split: T-10577 (record seen lessons, lessons score verb, rewrite proposals) then T-10578 (step follow rates, retire-flagged, weekly record); builders take M, not L
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Score and surface (likeliest).** Record per task which lessons and playbook steps it was shown. `sampo lessons score` then prints each item's one-shot rate, repeat rounds and refusals, with and without it, and flags the no-effect ones. A weekly run lists the bottom items for rewrite or removal, a…
- **Score and auto-prune.** The same measurement, but the weekly job itself retires or demotes flat items so match-serving stops showing them. This goes further than the DONE-WHEN requires, though "pruned" and "removed" in the title could ask for it.
- **Fix the current offenders too.** Build the scorer, then also act on today's data: convert or delete the ship-to-main playbook steps (83 of 304 followed) into guard or gate checks. "Fix the class, not the instance" suggests this is secondary.
- **Extend the existing playbook evals.** The DONE-WHEN names `test_playbook_use` and `test_playbook_evals`, so playbook-use tracking probably exists already. The request may only be to extend it to lessons and join it to task outcomes, not to build a new store.
Approaches:
- **Ledger events at serve time.** Where lessons and playbooks are matched and injected (likely `plugin/lib/sampo/hooks.py` and the brief or context builder), append a "shown" row with task id and stable item id. `lessons score` joins these rows to task outcomes in the ledger. First find what `test_p…
- **Reconstruct from history.** Replay the matcher over past tasks, or parse transcripts and briefs, to infer exposure. This gives immediate numbers, but matcher and lesson text drift, so it is only suitable as a labelled backfill.
- **Matched comparison.** "Without" means tasks where the item's match conditions were comparable (same kind, area and size), not all other tasks. Print n for both arms and flag "no effect" only above a minimum n. Otherwise print "insufficient data".
- **Holdout.** Deterministically withhold a matched item from a fraction of tasks, by hashing task and item. This gives a real causal "without" arm, at the cost of slower accumulation and changed serving behaviour. It is a good option to propose, but not to turn on silently.
Failure modes:
- **Confounded "without".** Lessons are served by match, so tasks that see one are the harder or riskier ones. A naive with/without rate then calls useful items useless, and pruning on it deletes them. With dozens of items and small n, "no effect" and "bottom" are also mostly noise.
- **Exposure recorded wrongly.** Rows may be written at match time even though the item was truncated or never injected. Subagent, lane or resumed sessions may lose the task id, repeated hooks may double count, and `fm` (`fmcli.py`) and `sampo` may serve through separate paths with only one instrumen…
- **Outcome definitions diverge.** The one-shot, rounds and refusal definitions must be the ones behind the 33.7% vs 36.3% figure. Open or abandoned tasks must be excluded, and refusals that happened before the item was shown shouldn't be credited to it. "Followed" for a step needs an observable sign…
- **Cost and dead output.** A write on the hot hook path can break `bench_hooks.py`. "Weekly" with no trigger never runs, so tie it to an existing scheduled or periodic mechanism. The `sampo lessons` verb may already exist in `cli.py` with other subcommands that `score` must not shadow.
## Dissent
- [ ] rival reading: **Score and auto-prune.** The same measurement, but the weekly job itself retires or demotes flat items so match-serving stops showing them. This goes further than the DONE-WHEN requires, though "pruned" and "removed" in the title could ask for it.
- [ ] rival reading: **Fix the current offenders too.** Build the scorer, then also act on today's data: convert or delete the ship-to-main playbook steps (83 of 304 followed) into guard or gate checks. "Fix the class, not the instance" suggests this is secondary.
- [ ] rival approach: **Ledger events at serve time.** Where lessons and playbooks are matched and injected (likely `plugin/lib/sampo/hooks.py` and the brief or context builder), append a "shown" row with task id and stable item id. `lessons score` joins these rows to task outcomes in the ledger. First find what `test_p…
- [ ] rival approach: **Reconstruct from history.** Replay the matcher over past tasks, or parse transcripts and briefs, to infer exposure. This gives immediate numbers, but matcher and lesson text drift, so it is only suitable as a labelled backfill.
- [ ] rival approach: **Matched comparison.** "Without" means tasks where the item's match conditions were comparable (same kind, area and size), not all other tasks. Print n for both arms and flag "no effect" only above a minimum n. Otherwise print "insufficient data".
- [ ] rival approach: **Holdout.** Deterministically withhold a matched item from a fraction of tasks, by hashing task and item. This gives a real causal "without" arm, at the cost of slower accumulation and changed serving behaviour. It is a good option to propose, but not to turn on silently.
