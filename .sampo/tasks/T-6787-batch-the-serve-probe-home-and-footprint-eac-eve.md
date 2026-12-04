---
id: T-6787
type: FEATURE
tier: M
status: planned
priority: normal
scope: [MASTER.md, docs/map/files-lib-2.md, docs/map/files-lib-4.md, docs/map/files-lib-5.md, plugin/lib/fmdeferral.py, plugin/lib/fmfoldpropose.py, plugin/lib/fmholdscore.py, plugin/lib/fmsmaller.py, plugin/lib/sampo/big.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/deferral.py, plugin/lib/sampo/foldpropose.py, plugin/lib/sampo/holdscore.py, plugin/lib/sampo/smaller.py, plugin/tests/test_big_giant_close.py, plugin/tests/test_big_giant_wave.py, plugin/tests/test_big_milestone_close.py, plugin/tests/test_defer_conditions.py, plugin/tests/test_fold_propose.py, plugin/tests/test_holdscore.py, plugin/tests/test_smaller_serve.py]
depends_on: [T-3516, T-4246, T-5007, T-5008, T-5010, T-5019, T-5020, T-5196, T-5214, T-5252, T-5324]
source: user
created: 2026-11-26T01:51:17Z
updated: 2026-11-26T01:51:17Z
asked: derived
batch: [T-5216, T-5224, T-5242, T-5243, T-5244, T-5253, T-5256, T-5259]
---
# Batch: The serve probe home and footprint: eac…; Every concern hold is scored an hour on; A GIANT wave names each miles…
## Raw request
> T-5216: Child serve of T-4318 (Smaller and as able): The serve probe home and footprint: each local profile size and VRAM share, and cannot-serve for a model too big for this box
> T-5224: Child c3 of T-4319 (The holds): Every concern hold is scored an hour on
> T-5242: Child c1 of T-4323 (The big tiers): A GIANT wave names each milestone by what it needs next
> T-5243: Child c2 of T-4323 (The big tiers): A milestone closes once as one merge on the build branch
> T-5244: Child c3 of T-4323 (The big tiers): A GIANT closes once with no merge of its own
> T-5253: Child f2 of T-4325 (The fold): Fold proposals: a reader file imported, drafts accepted in bulk
> T-5256: Child f3 of T-4325 (The fold): Fold rule drafts: built, merged, joined or stays for every item no reader ruled on
> T-5259: Child conditions of T-4326 (Day-time rhythm): Deferral conditions: closed T-X, usage under N and match
## Interpretation
Reading 1: do T-5216, T-5224, T-5242, T-5243, T-5244, T-5253, T-5256, T-5259 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6787. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5216: sampo smaller serve writes one row per local profile with its size and VRAM share from Ollama api/tags and api/ps, records a model whose size passes card memory plus most of free RAM as cannot-serve without loading or pulling it, and the new module is shimmed and mapped — verify with `python3 plugin/tests/run.py test_smaller_serve test_docs test_rename_aliases`
- [ ] T-5224: a booked hold an hour on scores acted, ignored or false as the Design says, one under an hour is pending, and an open concern no hold named counts as unheld — verify with `python3 plugin/tests/run.py test_holdscore`
- [ ] T-5242: on a GIANT, sampo big run and the next line say plan for a milestone with no Children, its own wave for an expanded one with a child open (never waiting on its own children), and close for one whose children are all in — verify with `python3 plugin/tests/run.py test_big_giant_wave`
- [ ] T-5243: sampo big close on a milestone of a GIANT lands it as one merge on the build branch through the T-5010 stages, then fast-forwards big/GIANT to the build head, also on a re-run after the merge; a big/GIANT with commits of its own is named with sampo big sync as the way on and left as it was; a sibling milestone after it then counts it landed; a big task under a big ancestor that is not a GIANT is still refused — verify with `python3 plugin/tests/run.py test_big_milestone_close test_big_close`
- [ ] T-5244: sampo big close on a GIANT refuses while a milestone is open or its merge is not on the build branch, runs its Integration criteria on the build head, makes no merge commit and runs no full gate, is not refused as moved there by hand when big/GIANT sits on the build branch, writes one big_close event, and a red criterion changes nothing — verify with `python3 plugin/tests/run.py test_big_giant_close test_big_close`
- [ ] T-5253: sampo fold propose --from FILE imports reader rows into fold-proposals.json with their source, a P4.m3 to resolving to its milestone and a built row taking the tracked path:line that names its done task, refuses a malformed row by its line number, never proposes over a set verdict and writes a fold_propose event; accept with ids or --only VERDICT promotes drafts through set_verdicts, reports each refusal and keeps a refused draft — verify with `python3 plugin/tests/run.py test_fold_propose`
- [ ] T-5256: sampo fold propose drafts every open unplaced item with no verdict and no reader draft, by rule and no model: built when recall.nearest_done names a done task a tracked line cites (that path:line is the evidence), merged into the older task of a steward_dup duplicate row, joined to the open big task sharing the most distinctive words, else stays, each with its reason and rule; a reader draft is never replaced and a partial steward_dup answer is said — verify with `python3 plugin/tests/run.py test_fold_propose`
- [ ] T-5259: deferral.parse takes closed T-2, usage under 60 and match beside date, reset, when PATH changes, installed NAME and exists PATH, and refuses a date more than FAR_DAYS ahead with a ValueError naming every kind; deferral.due and core.deferral_due say closed T-2 is due once T-2 is done, dropped or archived, usage under 60 only on a fresh weekly reading below 60 (an unknown one is not due), and match never by itself — verify with `python3 plugin/tests/run.py test_defer_conditions`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5216: failing tests on a fake loopback Ollama (api/tags, api/ps), a fake nvidia-smi and meminfo, and an oversized model the fake server sees no load or pull request for; then smaller.py with the footprint rows and the sampo smaller serve verb in cli.py  <- CURRENT
2. [ ] T-5216: the fmsmaller.py shim, its docs/map/files-lib-4.md entry and its one bullet under the MASTER.md plugin/lib modules index (test_docs, test_rename_aliases); T-3516 rewrites that index in its lane, so the bullet stays one line
3. [ ] T-5224: red tests on a seeded concerns ledger, book, briefs and concern_hold ledger events of the Design shape, one hold per class, plus pending and unheld
4. [ ] T-5224: holdscore.score over c.ledger_events(p, kinds=("concern_hold",)), concerns.fold and the concern show, answer and split times; the fmholdscore shim, its bullet in MASTER.md and its row in docs/map/files-lib-2.md (test_rename_aliases and test_docs require both)
5. [ ] T-5242: add big.giant_of and big.milestone_need, and use them in wave_state (a milestone's own children are not counted as what it waits on), the GIANT branch of _hand_out and wave_line
6. [ ] T-5242: test the three needs on a GIANT with three milestones, and that an XL or HUGE task wave is unchanged
7. [ ] T-5243: replace the refusal of a GIANT's milestone in task_close (through big.giant_of) with the top-level path plus the big/GIANT fast-forward (update-ref with the old tip; skipped when big/GIANT was never cut), on both the merge and the already-merged path
8. [ ] T-5243: test the merge, the fast-forward, the refused move and its message, the sibling counted landed, a re-run after a crash between the merge and the move, and a second run changing nothing
9. [ ] T-5244: add the GIANT path to task_close, before the already-merged check: no merge stage and no second full gate, a milestone counted in when its merge is on the build branch
10. [ ] T-5244: test an open milestone, a milestone done but not merged, a red criterion, a green close with big/GIANT on the build head, and a second run
11. [ ] T-5244: MASTER.md's fmbig line says a milestone of a GIANT lands on the build branch and a GIANT closes with no merge of its own
12. [ ] T-5253: red tests on a temp project with seeded briefs: a reader jsonl with a P4.m3 to, bare ids, a built_by with and without a tracked line naming it, a malformed line, an item already set; accept --only built, a refused draft kept
13. [ ] T-5253: foldpropose.py with the import, the evidence finder, fold-proposals.json under the lock, cmd_propose and cmd_accept; its shim and its row in docs/map/files-lib-5.md
14. [ ] T-5256: red tests on a temp project with seeded briefs: a done task named in a tracked file, two near duplicate open tasks, a milestone with a matching item, an item with no match, a reader draft left as it was
15. [ ] T-5256: the rule in foldpropose.py over recall.nearest_done, steward_dup.find with the limit and budget every open task needs, and the milestone word overlap; update the row in docs/map/files-lib-5.md
16. [ ] T-5259: write test_defer_conditions, then deferral.py (KINDS, FAR_DAYS, parse, due) and core.deferral_due delegating the new kinds; the due-deferral hint on the Next line (core.py:7631) offers a condition, not a date
17. [ ] T-5259: add plugin/lib/fmdeferral.py (the shim, as fmblocked.py), a MASTER.md bullet under 100 bytes and the docs/map/files-lib-5.md entry
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:17Z created
## Follow-ups captured
