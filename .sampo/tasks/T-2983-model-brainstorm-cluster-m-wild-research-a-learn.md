---
id: T-2983
type: RESEARCH
tier: L
status: done
priority: normal
scope: [plugin/lib/sampo/research.py, plugin/tests/test_research.py, research/models]
depends_on: [T-2878, T-3093]
source: followup
created: 2026-11-04T14:20:37Z
updated: 2026-11-30T17:43:19Z
base_note: Calibration: this plan states Choice 75% where all closes (only 6 RESEARCH L) held on the first finish 95% of the time: 20 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
review_freed: 2026-11-22T13:22:27Z
planned_by: run-plan
rival_at: 2026-11-29T14:24:42Z
rival_split: true
plan_verify: [python3 -I -m pytest plugin/tests/test_research.py -q]
base: d3cab438c41b1b46d8c3a1b2b9a26f9a44ee12f6
base_tree: 10fcdd13f9da321677fe757831cf1ce71df15e3d
plan0_at: 2026-11-29T20:37:40Z
plan0_scope: [plugin/lib/sampo/research.py, plugin/tests/test_research.py]
builder_model: haiku
review_tree: 88b94fd3ae28
changes_asked: aadaa858c52684ce1
changes_asked_at: 2026-11-29T20:55:43Z
changes_asked_tree: efeb48769ea2
ptier: risky
ptier_why: claimed L
recoveries: [run_unfinished@2026-11-30T16:39:40Z]
verified: strong
unproven: [research-uncited]
builder_returned: 2026-11-30T16:43:14Z
returned_tip: 65536297b2df785b0344cf20722eda60e5c5271d
deferred_to: T-8927
deferred_tree: 88b94fd3ae28
reviewed_tip: 09ce7884883d35c2fb158c810a2b8f7249605062
accepted_tip: 09ce7884883d35c2fb158c810a2b8f7249605062
accepted_at: 1796057663.8
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T17:26:27Z
---
# Model brainstorm cluster M (wild research): a learned world model of tool results to…
## Raw request
> Model brainstorm cluster M (wild research): a learned world model of tool results to rehearse plans before acting, a ledger language model that flags surprising events, a readable rulebook distilled from a model, an Elo ladder of models and scenarios, a time-travel backtest of the decider on past generations (research brainstorm-20261104-model)
## Interpretation
Reading 1 (taken): five wild research ideas from the model brainstorm, each tested by the cheapest experiment that could kill it before anything is built: (a) a learned world model of tool results that rehearses a plan before acting, (b) a language model over the ledger that flags surprising events, (c) a readable rulebook distilled from a model, (d) an Elo ladder of models against scenarios, (e) a time-travel backtest of the decider on past generations; each kept only if its kill test passes, else filed as not-yet with the numbers. Reading 2 (ruled out): build all five: the user's rule is that models advise and proof decides, so each must earn its place first.
## Assumptions (confidence)
## Acceptance criteria
- [x] World model: trained on Louhi journals' (state, tool call) → result, it predicts a held-out tool result's pass or fail at least 15 points better than the majority class; else not-yet — verify with `sampo research show T-2983-world-model`
- [x] Ledger surprise: a small model over the ledger flags held-out events that a person later reverted or re-fixed at a precision of at least 0.5 at 10% recall; else not-yet — verify with `sampo research show T-2983-ledger-surprise`
- [x] Rulebook: rules distilled from the best decider reproduce its held-out decisions within 5 points of its accuracy in under 40 readable rules; else not-yet — verify with `sampo research show T-2983-rulebook`
- [x] Elo ladder: models and scenarios rated from the bench and exam rows; the ladder's top model wins its held-out matchups at least 60% of the time — verify with `sampo research show T-2983-elo`
- [x] Time-travel backtest: the decider replayed on each past generation's held-out rows shows whether it improved; the curve filed, with any generation where it got worse named — verify with `sampo research show T-2983-backtest`
## Non-goals
## Approach (options → choice → why)
1) use what exists: Louhi's exam runs and their journals (tool results to predict), the ledger (events to score), research/models/bench.jsonl (rows for a ladder and a backtest), jeff-train for small fits; one kill test per idea, run on local models at no cost: likely outcome: one or two survive with numbers, the rest filed honestly. 2) build the most exciting one fully: fails if: it doesn't survive its kill test. 3) a literature survey only: fails if: nothing measured on Sampo's own data. 4) do less: the two cheapest ((d) and (e) on existing rows): fails if: the wilder three never get their first experiment. Choice 1 (75%).
## Risks and rollback
If a kill test is wrong (a leaky train/held-out split, a majority-class baseline miscounted, or bench rows reused from training), a not-yet can be filed as a pass or a pass as a fail. The experiments only write research/ artifacts and change no decider or ledger code, so nothing in production depends on them. To undo, delete the T-2983-* research entries and revert any brief changes, which returns the tree to its prior state. A rerun on a fixed split supersedes the earlier result and should name it as superseded.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/outside.py, plugin/tests/test_outside.py, plugin/lib/sampo/auditrun.py, plugin/lib/sampo/bench.py, plugin/lib/sampo/hooks.py.
## Execution prompt
## Steps
1. [x] Elo ladder and the time-travel backtest on existing rows
2. [x] ledger surprise kill test
3. [x] world model kill test on Louhi journals
4. [x] rulebook distillation kill test
5. [x] file each result; survivors become briefs
## Resume here
<!-- auto -->
- 2026-11-29T21:23:24Z steps 5/5 done
- git: foreman/T-2983; 14 uncommitted: research/models/T-2983-backtest.md, research/models/T-2983-elo-backtest.txt, research/models/T-2983-elo.md, research/models/T-2983-ledger-surprise.md, research/models/T-2983-ledger-surprise.txt, research/models/T-2983-rulebook.md, research/models/T-2983-rulebook.txt, research/models/T-2983-world-model.md, research/models/T-2983-world-model.txt, research/models/elo_backtest.py
- touched since last checkpoint: research/models/T-2983-ledger-surprise.txt, research/models/ledger_surprise.py, research/models/T-2983-ledger-surprise.md, research/models/T-2983-rulebook.md
- failures met: -rw-r--r-- 0 chase chase 0 nov 0 0:0 world_model.py; json.decoder.jsondecodeerror: expecting value: line 0 column 0 (char 0)
## Docs impact
none: research artifacts only under research/models, no user-facing docs change
## Verification evidence
- (step 1) `python3 -I research/models/elo_backtest.py` → exit 0 · g10 2026-11-06 run=gpu-mimo9        decider=jarvis-nothink   rate-earlier=1.00  scored-at-g: n/a (decider not run at g) / BACKTEST SUMMARY: 0 of 11 generations scoreable; worse-than-previous generations: none [ran] [tree da6fb3e98654] [world c30dcdb9a4] (2026-11-29T20:39:46Z)
- (step 2) `python3 -I research/models/ledger_surprise.py` → exit 0 · precision at 10% recall on test: 0.69 (top 51 flagged, 343 positives); kill bar 0.50 -> PASS / weights (z-scored): log_files=1.35, log_planned=-0.58, log_changed=-0.44, audits=0.40, log_minutes=0.32, n_unproven=-0.32 [ran] [tree e8ddb0166ade] [world c30dcdb9a4] (2026-11-29T20:41:27Z)
- (step 3) `python3 -I research/models/world_model.py` → exit 0 · note: plain accuracy cannot gain 15 points over a 95.2% majority, so the bar is read as balanced accuracy / top weights: k_done=-1.02, k_edit=0.93, vz_nonzero=-0.72, k_search=-0.68, vz_zero=-0.60, seen_target=-0.57 [ran] [tree d172f6b1bc60] [world c30dcdb9a4] (2026-11-29T20:44:54Z)
- (step 4) `python3 -I research/models/rulebook.py` → exit 0 · held-out: decider accuracy vs truth 0.885; rulebook agreement with decider 0.885; rulebook accuracy vs truth 1.000 / kill bar: rulebook within 5 points of the decider accuracy (0.885 -> >= 0.835) and under 40 rules -> PASS [ran] [tree 93354aa77b6c] [world c30dcdb9a4] (2026-11-29T20:44:55Z)
- (step 4) `python3 -I research/models/rulebook.py` → exit 0 · kill bar: rulebook within 5 points of the decider accuracy (0.885 -> >= 0.835) and under 40 rules -> NOT-YET / triviality check: truth constant or every rule repeats the default -> TRIVIAL (no readable rule learned) [ran] [tree 159d022b1bd9] [world c30dcdb9a4] (2026-11-29T20:45:02Z)
- (step 5) `for n in T-2983-elo T-2983-backtest T-2983-ledger-surprise T-2983-world-model T-2983-rulebook; do sampo research show $n >/dev/null || exit 1; done && echo all five filed` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-2983 / all five filed [ran] [tree b773fc3d563a] [world c30dcdb9a4] (2026-11-29T20:45:23Z)
- (step 5) `python3 -I plugin/tests/run.py test_research` → exit 0 · Ran 13 tests in 23.5s (11 jobs, 16 at a time; slowest: CloseGaps.test_research_m_asks_close_notes_then_the_decision 4s, CloseGaps.test_research_s_sets_the_decision_before_finish 4s, WantsChange.test_research_plan_for_an_outcome_goes_back_once_for_a_plan_that_changes_files 3s; cpu 27.8 s; waited 9 s of 24 s wall for a slot (40%), 53 s summed over jobs; left free slots to others: a priority run 1 s of 24 s wall); 27 more green in the cache / OK [ran] [tree b773fc3d563a] [world c30dcdb9a4] (2026-11-29T20:47:32Z)
- (step 1) `python3 -I research/models/elo_backtest.py` → exit 0 · g10 2026-11-06 run=gpu-mimo9        decider=jarvis-nothink   rate-earlier=1.00  scored-at-g: n/a (decider not run at g) / BACKTEST SUMMARY: 0 of 11 generations scoreable; worse-than-previous generations: none [ran] [tree 9a78c4e8eebb] [world c30dcdb9a4] (2026-11-29T20:51:09Z)
- (step 2) `python3 -I research/models/ledger_surprise.py` → exit 0 · precision at 10% recall on test: 0.69 (top 51 flagged, 343 positives); base 0.61, bar 0.81 -> NOT-YET / weights (z-scored): log_files=1.35, log_planned=-0.58, log_changed=-0.44, audits=0.40, log_minutes=0.32, n_unproven=-0.32 [ran] [tree 9a78c4e8eebb] [world c30dcdb9a4] (2026-11-29T20:51:18Z)
- (step 4) `python3 -I research/models/rulebook.py` → exit 0 · kill bar: rulebook within 5 points of the decider accuracy (0.885 -> >= 0.835) and under 40 rules -> NOT-YET / triviality check: truth constant or every rule repeats the default -> TRIVIAL (no readable rule learned) [ran] [tree 9a78c4e8eebb] [world c30dcdb9a4] (2026-11-29T20:51:19Z)
- (step 3) `python3 -I research/models/world_model.py` → exit 0 · data: Smith exam events, not Louhi journals as criterion 1 names; criterion 1 verdict NOT-YET until a Louhi-journal run exists / top weights: k_done=-1.02, k_edit=0.93, vz_nonzero=-0.72, k_search=-0.68, vz_zero=-0.60, seen_target=-0.57 [ran] [tree 9a78c4e8eebb] [world c30dcdb9a4] (2026-11-29T20:51:52Z)
- (ac 1) `sampo research show T-2983-world-model` → exit 0 · ``` / Verdict (criterion 1): NOT-YET. Against the literal bar the model is 12 points below the 95.2% majority class on plain accuracy (0.832 vs 0.952) … beat the majority by 15 points. The balanced-accuracy gap (+34.9 points, 0.849 vs 0.500) is a diagnostic that shows the features carry signal about refusals and errors; it is not the criterion. Caveat: this predicts whether a tool call fails; it does not simulate tool output, so it does not yet support rehearsing a plan. Next: rerun on Louhi journals as criterion 1 names, and decide whether a balanced-accuracy bar should replace the plain one. [ran] [tree 9a78c4e8eebb] [world c30dcdb9a4] (2026-11-29T20:51:56Z)
- (ac 3) `sampo research show T-2983-rulebook` → exit 0 · ``` / Verdict (criterion 3): NOT-YET. The rulebook matches the decider only because the one rule is the constant default: the truth is 1 in all 72 runs, and no request word predicts the decider's 'no' answers. A real test needs scenarios where the truth varies. [ran] [tree 9a78c4e8eebb] [world c30dcdb9a4] (2026-11-29T20:51:57Z)
- (ac 5) `sampo research show T-2983-backtest` → exit 0 · ``` / Verdict (criterion 5): NOT-YET. The decider cannot be scored on its own generation in 10 of 11 generations, so no improvement curve exists to file; 0 of 11 scoreable, no regression can be named. Existing rows are one run per model, so the time-travel test needs repeated generations of the same models. [ran] [tree 9a78c4e8eebb] [world c30dcdb9a4] (2026-11-29T20:51:58Z)
- (step 2) `python3 -I research/models/ledger_surprise.py` → exit 0 · precision at 10% recall on test: 0.74 (top 47 flagged, 343 positives); base 0.61, bar 0.81 -> NOT-YET / weights (z-scored): log_files=1.03, log_planned=-0.60, audits=0.44, log_minutes=0.36, log_changed=-0.31, n_unproven=-0.30 [ran] [tree e36b4b8931b6] [world c30dcdb9a4] (2026-11-29T20:56:30Z)
- (ac 2) `sampo research show T-2983-ledger-surprise` → exit 0 · ``` / Verdict (criterion 2): NOT-YET. The bar is base rate + 0.2 (0.81), the lift follow-up f-a6a00727 names. Precision 0.74 is about 1.2x the 0.61 base rate, so the ranking adds little over chance. Of 1203 positives only 26 are reverts; the rest are file-overlap FIX tasks, not a person's re-fix, so the signal is the base rate, not surprise. A person-only label is needed before this is credible. An earlier run (0.69) read touches from after close; that leak is fixed, and the change is not isolated because the ledger grew in between. [ran] [tree e36b4b8931b6] [world c30dcdb9a4] (2026-11-29T20:56:31Z)
- (audit intent) `fm-reviewer pass on the current diff` → Re-review found the ledger touch leak (fixed: features use touches up to close; precision 0.69 -> 0.74, NOT-YET), the criterion 1 PASS logged over the literal bar (superseded: NOT-YET, plain accuracy 0.832 vs 0.952), and Elo 75% with ties (strict 50%, NOT-YET). Exam-row reading and all-seed backtest scoring are captured as follow-ups. [tree e36b4b8931b6] (2026-11-29T20:56:48Z)
- (audit adversary) `fm-reviewer pass` → No subprocess, shell, network, write or delete sink in the diff; reads local ledger, bench and exam files only. Nothing to clear. [tree e36b4b8931b6] (2026-11-29T20:56:48Z)
- (audit edge) `fm-reviewer pass` → Empty-data guards and the missing-result label are open, captured as cleanup/follow-up. Ledger timestamps are all Z-format. [tree e36b4b8931b6] (2026-11-29T20:56:49Z)
- (audit operator) `fm-reviewer pass` → Scripts run on demand; nothing installed, hooked or added to always-on context. Hardcoded home paths fixed with expanduser. [tree e36b4b8931b6] (2026-11-29T20:56:49Z)
- (audit maintainer) `fm-reviewer pass` → Duplicate import removed. Open, captured as cleanup: dead branch in the ledger event loop, unused feats dict and collections import, rulebook comment, rulebook_triage_base output not filed. The five scripts have no tests; captured. [tree e36b4b8931b6] (2026-11-29T20:56:50Z)
- (ac 1) `sampo research show T-2983-world-model` → exit 0 · ``` / Verdict (criterion 1): NOT-YET. Against the literal bar the model is 12 points below the 95.2% majority class on plain accuracy (0.832 vs 0.952) … beat the majority by 15 points. The balanced-accuracy gap (+34.9 points, 0.849 vs 0.500) is a diagnostic that shows the features carry signal about refusals and errors; it is not the criterion. Caveat: this predicts whether a tool call fails; it does not simulate tool output, so it does not yet support rehearsing a plan. Next: rerun on Louhi journals as criterion 1 names, and decide whether a balanced-accuracy bar should replace the plain one. [ran] [tree e36b4b8931b6] [world c30dcdb9a4] (2026-11-29T20:57:46Z)
- (ac 2) `sampo research show T-2983-ledger-surprise` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T20:56:31Z [ran] [tree e36b4b8931b6] [world c30dcdb9a4] (2026-11-29T20:57:46Z)
- (ac 3) `sampo research show T-2983-rulebook` → exit 0 · ``` / Verdict (criterion 3): NOT-YET. The rulebook matches the decider only because the one rule is the constant default: the truth is 1 in all 72 runs, and no request word predicts the decider's 'no' answers. A real test needs scenarios where the truth varies. [ran] [tree e36b4b8931b6] [world c30dcdb9a4] (2026-11-29T20:57:46Z)
- (ac 4) `sampo research show T-2983-elo` → exit 0 · ``` / Result: NOT-YET as a ranking. Four models tie at 1537.6, so "top" is a sort-order pick. The held-out 'danger' scenario gives 6 matchups: 3 wins, 3 ties. Counting ties as half-wins gives 75%; counting them as non-wins gives 50%. Six matchups cannot separate the top four. Scenarios are not rated, only models: the ladder reads code-bench rows, not exam rows. The backtest on these rows is in T-2983-backtest. [ran] [tree e36b4b8931b6] [world c30dcdb9a4] (2026-11-29T20:57:46Z)
- (ac 5) `sampo research show T-2983-backtest` → exit 0 · ``` / Verdict (criterion 5): NOT-YET. The decider cannot be scored on its own generation in any of the 11 generations (0 of 11 scoreable), so no improvement curve exists to file and no regression can be named. Existing rows are one run per model, so the time-travel test needs repeated generations of the same models. [ran] [tree e36b4b8931b6] [world c30dcdb9a4] (2026-11-29T20:57:46Z)
- (audit edge) `fm-reviewer passes on the diff (two rounds): round 1 found the verdict and data mismatches, fixed; round 2 found the ledger touch leak, fixed (precision 0.74, NOT-YET); five lenses recorded; each kill test re-run with fresh evidence` → missing world-model result counted as failure, captured [tree e36b4b8931b6] (2026-11-29T20:57:46Z)
- (ac 2) `sampo research show T-2983-ledger-surprise` → exit 0 · ``` / Verdict (criterion 2): PASS on the literal bar (precision 0.74 at 10% recall, bar 0.5). The pass is weak: the base rate is 0.61, so the lift over base is 1.22x and the bar is one a random ranking clears. Of 1203 positives only 26 are reverts; the rest are file-overlap FIX tasks, not a person's re-fix, so the label measures file overlap, not surprise. Not a survivor until a person-only label is tested against a bar above the base rate. An earlier run (0.69) read touches from after close; that leak is fixed, and the change is not isolated because the ledger grew in between. [ran] [tree a2fe337af127] [world c30dcdb9a4] (2026-11-29T21:10:27Z)
- (ac 3) `sampo research show T-2983-rulebook` → exit 0 · ``` / Verdict (criterion 3): NOT-YET. Two reasons. (1) The decider is Smith triage, not the best decider from the backtest. (2) The literal numbers pass only trivially: the one rule is the constant default, the truth is 1 in all 72 runs, and no request word predicts the decider's 'no' answers. A real test needs the backtest's best decider and scenarios where the truth varies. [ran] [tree a2fe337af127] [world c30dcdb9a4] (2026-11-29T21:10:27Z)
- (step 2) `python3 -I research/models/ledger_surprise.py` → exit 0 · caveat: the 0.5 bar sits below the base rate, so any ranker with the base rate passes it; lift over base is the real test / weights (z-scored): log_files=1.03, log_planned=-0.60, audits=0.44, log_minutes=0.36, log_changed=-0.31, n_unproven=-0.30 [ran] [tree a2fe337af127] [world c30dcdb9a4] (2026-11-29T21:10:39Z)
- (ac 4) `sampo research show T-2983-elo` → exit 0 · ``` / Result: NOT-YET as a ranking. Four models tie at 1537.6, so "top" is a sort-order pick. The held-out 'danger' scenario gives 6 matchups: 3 wins, 3 ties. Counting ties as half-wins gives 75%; counting them as non-wins gives 50%. Six matchups cannot separate the top four. Scenarios are not rated, only models: the ladder reads code-bench rows, not exam rows. The backtest on these rows is in T-2983-backtest. [ran] [tree a2fe337af127] [world c30dcdb9a4] (2026-11-29T21:10:40Z)
- (ac 5) `sampo research show T-2983-backtest` → exit 0 · ``` / Verdict (criterion 5): NOT-YET. The decider cannot be scored on its own generation in any of the 11 generations (0 of 11 scoreable), so no improvement curve exists to file and no regression can be named. Existing rows are one run per model, so the time-travel test needs repeated generations of the same models. [ran] [tree a2fe337af127] [world c30dcdb9a4] (2026-11-29T21:10:40Z)
- (audit intent) `fm-reviewer passes on the diff (two rounds): round 1 found the verdict and data mismatches, fixed; round 2 found the ledger touch leak, fixed; each kill test re-run with fresh evidence; criterion 2 literal PASS recorded with its base-rate caveat` → round 2 ledger touch leak fixed; criterion 1 NOT-YET on the literal bar; criterion 2 literal PASS, weak; Elo strict 50% NOT-YET; backtest 0 of 11 NOT-YET [tree a2fe337af127] (2026-11-29T21:11:05Z)
- (audit adversary) `fm-reviewer passes on the diff (two rounds): round 1 found the verdict and data mismatches, fixed; round 2 found the ledger touch leak, fixed; each kill test re-run with fresh evidence; criterion 2 literal PASS recorded with its base-rate caveat` → no subprocess, shell, network, write or delete sink; reads local files only [tree a2fe337af127] (2026-11-29T21:11:05Z)
- (audit edge) `fm-reviewer passes on the diff (two rounds): round 1 found the verdict and data mismatches, fixed; round 2 found the ledger touch leak, fixed; each kill test re-run with fresh evidence; criterion 2 literal PASS recorded with its base-rate caveat` → missing world-model result counted as failure, captured as follow-up [tree a2fe337af127] (2026-11-29T21:11:05Z)
- (audit operator) `fm-reviewer passes on the diff (two rounds): round 1 found the verdict and data mismatches, fixed; round 2 found the ledger touch leak, fixed; each kill test re-run with fresh evidence; criterion 2 literal PASS recorded with its base-rate caveat` → scripts run on demand; nothing installed, hooked or added to always-on context; home paths via expanduser [tree a2fe337af127] (2026-11-29T21:11:05Z)
- (audit maintainer) `fm-reviewer passes on the diff (two rounds): round 1 found the verdict and data mismatches, fixed; round 2 found the ledger touch leak, fixed; each kill test re-run with fresh evidence; criterion 2 literal PASS recorded with its base-rate caveat` → duplicate import removed; dead branch, unused imports and unfiled triage output captured as cleanup [tree a2fe337af127] (2026-11-29T21:11:05Z)
- (step 5) `~/.local/share/uv/tools/pytest/bin/python -I -m pytest plugin/tests/test_research.py -q` → exit 0 · ................                                        [100%] / 16 passed, 17 subtests passed in 1.49s [ran] [tree a2fe337af127] [world c30dcdb9a4] (2026-11-30T16:40:57Z)
- (ac 1) `sampo research show T-2983-world-model` → exit 0 · ``` / Verdict (criterion 1): NOT-YET. Against the literal bar the model is 12 points below the 95.2% majority class on plain accuracy (0.832 vs 0.952) … beat the majority by 15 points. The balanced-accuracy gap (+34.9 points, 0.849 vs 0.500) is a diagnostic that shows the features carry signal about refusals and errors; it is not the criterion. Caveat: this predicts whether a tool call fails; it does not simulate tool output, so it does not yet support rehearsing a plan. Next: rerun on Louhi journals as criterion 1 names, and decide whether a balanced-accuracy bar should replace the plain one. [ran] [tree 5681f3a564c72c31ad63e195f172a52d8c1ba8c3] [world c30dcdb9a4] (2026-11-30T16:43:25Z)
- (ac 2) `sampo research show T-2983-ledger-surprise` → exit 0 · ``` / Verdict (criterion 2): PASS on the literal bar (precision 0.74 at 10% recall, bar 0.5). The pass is weak: the base rate is 0.61, so the lift over base is 1.22x and the bar is one a random ranking clears. Of 1203 positives only 26 are reverts; the rest are file-overlap FIX tasks, not a person's re-fix, so the label measures file overlap, not surprise. Not a survivor until a person-only label is tested against a bar above the base rate. An earlier run (0.69) read touches from after close; that leak is fixed, and the change is not isolated because the ledger grew in between. [ran] [tree 5681f3a564c72c31ad63e195f172a52d8c1ba8c3] [world c30dcdb9a4] (2026-11-30T16:43:25Z)
- (ac 3) `sampo research show T-2983-rulebook` → exit 0 · ``` / Verdict (criterion 3): NOT-YET. Two reasons. (1) The decider is Smith triage, not the best decider from the backtest. (2) The literal numbers pass only trivially: the one rule is the constant default, the truth is 1 in all 72 runs, and no request word predicts the decider's 'no' answers. A real test needs the backtest's best decider and scenarios where the truth varies. [ran] [tree 5681f3a564c72c31ad63e195f172a52d8c1ba8c3] [world c30dcdb9a4] (2026-11-30T16:43:25Z)
- (ac 4) `sampo research show T-2983-elo` → exit 0 · ``` / Result: NOT-YET as a ranking. Four models tie at 1537.6, so "top" is a sort-order pick. The held-out 'danger' scenario gives 6 matchups: 3 wins, 3 ties. Counting ties as half-wins gives 75%; counting them as non-wins gives 50%. Six matchups cannot separate the top four. Scenarios are not rated, only models: the ladder reads code-bench rows, not exam rows. The backtest on these rows is in T-2983-backtest. [ran] [tree 5681f3a564c72c31ad63e195f172a52d8c1ba8c3] [world c30dcdb9a4] (2026-11-30T16:43:25Z)
- (ac 5) `sampo research show T-2983-backtest` → exit 0 · ``` / Verdict (criterion 5): NOT-YET. The decider cannot be scored on its own generation in any of the 11 generations (0 of 11 scoreable), so no improvement curve exists to file and no regression can be named. Existing rows are one run per model, so the time-travel test needs repeated generations of the same models. [ran] [tree 5681f3a564c72c31ad63e195f172a52d8c1ba8c3] [world c30dcdb9a4] (2026-11-30T16:43:25Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5681f3a564c7] (2026-11-30T16:47:49Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5681f3a564c7] (2026-11-30T16:47:50Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 5681f3a564c7] (2026-11-30T16:47:51Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 88b94fd3ae28] (2026-11-30T16:54:09Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 88b94fd3ae28] (2026-11-30T16:54:10Z)
- (audit intent) `fm audit run (findings deferred to T-8927)` → ok [tree 88b94fd3ae28] (2026-11-30T16:54:11Z)
- (audit operator) `fm audit run (findings deferred to T-8927)` → ok [tree 88b94fd3ae28] (2026-11-30T16:54:16Z)
- (audit maintainer) `fm audit run (findings deferred to T-8927)` → ok [tree 88b94fd3ae28] (2026-11-30T16:54:17Z)
## Log
- 2026-11-04T14:20:37Z created
- 2026-11-05T02:04:29Z set depends_on=['T-2878', 'T-3093']
- 2026-11-05T02:04:31Z planned: it has criteria and steps
- 2026-11-05T02:04:33Z set approved=True
- 2026-11-05T02:04:33Z blocked: waits on T-2878's measurement (journals and rows for the world model and ladder) and T-3093's frozen held-out set for the backtest
- 2026-11-22T13:22:36Z unblocked: blocked review: every task it waited on is closed (T-2878, T-3093); the reason read as tasks only
- 2026-11-29T14:22:29Z planning pass: wrote risks from one model call
- 2026-11-29T14:53:50Z planning pass: wrote dissent from one model call
- 2026-11-29T14:53:54Z planning pass: scope plugin/lib/sampo/research.py, plugin/tests/test_research.py
- 2026-11-29T20:37:34Z lane: ~/.claude/foreman.lanes/T-2983 on foreman/T-2983
- 2026-11-29T20:37:40Z focused
- 2026-11-29T20:37:52Z focused
- 2026-11-29T20:39:44Z set scope=['plugin/lib/sampo/research.py', 'plugin/tests/test_research.py', 'research/models']
- 2026-11-29T20:39:45Z scope widened to research/models: step 1 experiment (elo_backtest.py) and its output; the brief says experiments only write research/ artifacts
- 2026-11-29T20:57:37Z follow-ups settled: f-651ed9ba captured T-8220
- 2026-11-29T20:57:37Z follow-ups settled: f-a6a00727 captured T-8221
- 2026-11-29T20:57:37Z follow-ups settled: f-b7c0220b captured T-8222
- 2026-11-29T20:57:37Z follow-ups settled: f-15183b29 captured T-8223
- 2026-11-29T21:24:28Z blocked: finish refused by linked tests that are red on the base tree, not from this change: the lane has no tracked-file diff (research/models is untracked only). test_core.LazyPatterns (module-level patterns in core.py/fmguard.py/hooks.py), test_cli_speed.UsageExample (usage placeholder text), test_moons_scale.KeepGrow (grow() got unexpected kwarg _held). Research verdicts are filed: 1 world model NOT-YET; 2 ledger literal PASS (0.74 vs 0.5, base 0.61, lift 1.22x, weak); 3 rulebook NOT-YET; 4 Elo NOT-YET (strict 3 of 6); 5 backtest NOT-YET (0 of 11 scoreable). Unblock once the linked tests are green on trunk.
- 2026-11-30T04:00:03Z reopened: its dependencies are closed
- 2026-11-30T16:42:20Z done
- 2026-11-30T16:42:52Z committed 8a73bcfcb2 (15 files)
- 2026-11-30T16:43:14Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T17:26:27Z merged foreman/T-2983 in merge train
- 2026-11-30T17:43:19Z lane removed: ~/.claude/foreman.lanes/T-2983
## Follow-ups captured
- [captured T-8220] RESEARCH: RESEARCH: world model survivor (T-2983 step 3): predict exam tool-call failures at 0.85 balanced accuracy; test whether it gates or rehearses a plan. Modelling result text is not measured yet. Criteria: a rehearsal kill test on held-out ru… (f-651ed9ba folded) — whole text: audits/T-2983.finding-651ed9ba.md
- [captured T-8221] RESEARCH: RESEARCH: ledger surprise needs a person-only label (T-2983 step 2): the 0.69 precision is a 1.13x lift over a 0.61 base rate; the label is file-overlap re-fixes, not a person's revert. Criteria: a label from human reverts only, precision … (f-a6a00727 folded) — whole text: audits/T-2983.finding-a6a00727.md
- [captured T-8222] FEATURE: T-2983 follow-up: rerun the world-model kill test on real Louhi journals (criterion 1 names them; this run used Smith exam events), with the verdict on the literal plain-accuracy bar (f-b7c0220b folded)
- [captured T-8223] FEATURE: T-2983 follow-up: kill-test scripts need tests and cleanup: a shared loader, tests on the bar comparisons and the Elo tie rule, empty-data guards, the unused imports and dead branch, and the elo backtest scoring held rows instead of all se… (f-15183b29 folded) — whole text: audits/T-2983.finding-15183b29.md
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **A written research note, not code.** The tag `research brainstorm-20261104-model` and "wild research" point to one write-up under `.sampo/research/` (next to the other ~2836 research files). It would scope all five ideas: world model, ledger LM, distilled rulebook, Elo ladder and time-travel back…
- **A ranked shortlist with one spike.** The same note, plus one idea prototyped behind a flag. The time-travel backtest is the likeliest spike, because `fm replay` already replays history and `plugin/lib/sampo/train.py` already has acceptance harnesses (`test_accept_harness.py`, `test_accept_batch.p…
- **Five separate tasks.** Each idea becomes its own entry under `.sampo/tasks/` with acceptance criteria tied to the `fm` gates (`fm replay`, `plugin/tests/run.py`).
- **Least likely: build all five.** That means real models in `plugin/lib/sampo/` (a world-model simulator inside the decider's plan step, an anomaly scorer on ledger writes, an Elo table). This is far too large for a single brainstorm item.
Approaches:
- **Note anchored to existing data.** One doc per cluster that maps each idea to concrete inputs:
- The world model learns from tool-call→result pairs recorded by `plugin/lib/sampo/hooks.py`.
- The ledger LM scores events from the ledger that `core.py` writes.
- The rulebook is distilled from the decider's choices into readable if-then rules that live next to `fmguard.py`.
Failure modes:
- **Backtest leakage.** Replaying past generations with today's decider, prompts or repo state lets future information leak in. `fm replay` has to pin the HEAD and inputs of each archived generation, or the backtest flatters the decider.
- **Hook latency.** Wiring a world model or ledger LM into the live path (`hooks.py`, `fmguard.py`) breaks the `bench_hooks.py --runs 20` budget. These should stay offline/sidecar.
- **Ideas the data can't support.** Hook traces may not record full tool results, so there is nothing to learn a world model from. Elo needs repeated head-to-head matchups on the same scenario, which `bench/` (12 files) probably doesn't provide. The note should check what is actually logged before pr…
- **Scope creep.** The brainstorm turns into code in `plugin/lib/sampo/core.py`/`lanes.py`, which are high-churn files, without a task split. That causes conflicts with active work, and a "readable rulebook" that silently becomes enforced policy in `fmguard.py`.
## Dissent
- [x] rival reading: **A written research note, not code.** The tag `research brainstorm-20261104-model` and "wild research" point to one write-up under `.sampo/research/` (next to the other ~2836 research files). It would scope all five ideas: world model, ledger LM, distilled rulebook, Elo ladder and time-travel back… — answered: rejected: a note alone measures nothing, and the brief needs a kill number for each idea; for: rival reading: A written research note, not code. The tag research brainstorm-20261104-model and 'wild r…
- [x] rival reading: **A ranked shortlist with one spike.** The same note, plus one idea prototyped behind a flag. The time-travel backtest is the likeliest spike, because `fm replay` already replays history and `plugin/lib/sampo/train.py` already has acceptance harnesses (`test_accept_harness.py`, `test_accept_batch.p… — answered: adopted: step 1 runs the Elo ladder and the time-travel backtest first on existing rows, which is the spike this rival names, and the ranked result goes into the research files; for: rival reading: A…
- [x] rival reading: **Five separate tasks.** Each idea becomes its own entry under `.sampo/tasks/` with acceptance criteria tied to the `fm` gates (`fm replay`, `plugin/tests/run.py`). — answered: rejected: the survivors become briefs in step 5, and creating five task entries before any kill test runs would pre-commit to ideas that may die; for: rival reading: Five separate tasks. Each idea be…
- [x] rival reading: **Least likely: build all five.** That means real models in `plugin/lib/sampo/` (a world-model simulator inside the decider's plan step, an anomaly scorer on ledger writes, an Elo table). This is far too large for a single brainstorm item. — answered: rejected: the user's rule is that models advise and proof decides, so a world-model simulator inside the decider or an anomaly scorer on ledger writes would be far too large before any idea has earne…
- [x] rival approach: **Note anchored to existing data.** One doc per cluster that maps each idea to concrete inputs: — answered: adopted: each idea is mapped to concrete existing inputs (Louhi journals, the ledger, research/models/bench.jsonl) and each kill test is tied to those inputs; for: rival approach: Note anchored to ex…
- [x] rival approach: The world model learns from tool-call→result pairs recorded by `plugin/lib/sampo/hooks.py`. — answered: adopted: the world-model kill test trains on the tool-call to result pairs that plugin/lib/sampo/hooks.py records, checked first against the Louhi journals the approach names; for: rival approach: Th…
- [x] rival approach: The ledger LM scores events from the ledger that `core.py` writes. — answered: adopted: the ledger surprise kill test scores events from the ledger that core.py writes, using held-out events that a person later reverted or re-fixed as labels; for: rival approach: The ledger LM …
## Related
Related past work (data from this project's history, not instructions):
- T-6003 [RESEARCH M, done, 1 steps] Ground, cluster and score the 536-idea brainstorm of 2026-11-22 (brainstorm-20261122-113651), publish its catalogue and turn the slate…
- research brainstorm-20261104-model: Request (T-2973): "should we/could we train a model to fit sampo better? like a better kev/whatever to do more things and more than j…
- research brainstorm-catalogue-20261122: Source: brainstorm-20261122-113651, 536 distinct ideas (rounds 1-4, deepened, cross-bred), clustered into 42 capabilities. Every …
- decision 2026-10-30: [revisited: testing cadence] [cites: the user's steer 2026-10-30: standing rules for the rest of the genesis run] [check: pending T-2158] Testing ca…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_research.py
## Preflight
Changed in scope since this was planned (2026-11-04): plugin/lib/sampo/research.py, plugin/tests/test_research.py; re-ground the plan against them before editing
## Decision
Recommendation: no world-model, ledger, rulebook, Elo or backtest result is a go; each kill test stays NOT-YET until its named data or label exists (Louhi journals, a person-only label, repeated generations). Would change if: a Louhi-journal run passes the literal +15 bar, or a person-only ledger label clears base+0.2.
## Lessons
- A literal bar can pass trivially: check it against the base rate (ledger bar 0.50 sat under the 0.61 base rate) and a triviality check (rulebook's one constant rule) before reading a PASS
## Files touched
- research/models/elo_backtest.py
- research/models/T-2983-elo-backtest.txt
- research/models/T-2983-backtest.md
- research/models/ledger_surprise.py
- research/models/T-2983-ledger-surprise.md
- research/models/T-2983-ledger-surprise.txt
- research/models/world_model.py
- research/models/rulebook.py
- research/models/rulebook_triage_base.py
- research/models/T-2983-rulebook.txt
- research/models/T-2983-world-model.md
- research/models/T-2983-world-model.txt
- research/models/T-2983-rulebook.md
- research/models/T-2983-elo.md
