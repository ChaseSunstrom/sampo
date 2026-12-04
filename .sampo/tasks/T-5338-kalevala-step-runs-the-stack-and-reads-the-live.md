---
id: T-5338
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala_depth_run.py]
depends_on: [T-5336, T-5018, T-3265, T-5330]
source: user
created: 2026-11-19T06:14:02Z
updated: 2026-11-26T01:51:22Z
parent: T-4339
big_key: wire
big_sig: 1d52cdc2
harness_plan: big
batched_in: T-6796
---
# Kalevala step runs the stack and reads the live setup
## Raw request
> Child wire of T-4339 (Depth): Kalevala step runs the stack and reads the live setup
## Interpretation
T-4339's Design, the interfaces this child touches:
- interface: kalevala_setups (new): KNOBS, the generation process settings a level may vary: k (towers at once, kalevala.step at kalevala.py:354), share (the fraction in kalevala.share, kalevala.py:297), caps_max (CAPS_MAX, kalevala.py:470) and stage_model (the model a tower exam run answers on, sampo exam run RUN --model); a setup is a dict id, level, parent, knobs with the id a hash of the knobs; variants(setup, n); adopt(p, level, setup_id, gain) writes kalevala/levels/L/live.json through kalevala._act (kalevala.py:690) with an undo and appends its live span (setup id, from round, at); live(p, level) reads it, defaults when none; history(p, level) gives the spans in order
- interface: kalevala_trials (new): results(p, level, setup_id) gives per scenario closed or not from the tower exam lines (rune.exam_lines, read as kalevala._tower_scores at kalevala.py:451 does: train split, a scenario counts when every graded line of its run closed it) whose at falls inside that setup live spans; runner(p, level) is the levelcache runner, a result or pending; next(p, level, candidates) names the candidate to make live for the next span
- decision: the live knobs are read where the process uses them: step takes k when --k is not given, share(p) gives its fraction of the day cap (share() with no argument stays as today for rune._kalevala, rune.py:1263), the capabilities writer takes caps_max (kalevala.py:499), and the exam run command a blocked stage names carries --model with the stage model; with no live setup each is as today
- note: kalevala.py also changes in lanes T-3843, T-3326, T-5037, T-5014 and T-5025 (additions, none a rewrite; the last three land first through the milestone chain T-4336, T-4337); only wire edits kalevala.py here and it lands last, so it merges onto them once
## Assumptions (confidence)
## Acceptance criteria
- [ ] with no live setup step, share, the capabilities file and the stage commands are as today; with a live setup step runs at most its k towers, share(p) gives its fraction of the day cap, a tower capabilities.md holds its caps_max newest rows and the exam run command a blocked stage names carries --model with its stage model; at depth 3 step ticks the stack after its round, at depth 1 and 2 it never calls tick; status prints one line per level and the sessions and compactions the run went across; step --dry-run at depth 4 prints per level Claude spend, local GPU hours and wall time and writes nothing — verify with `python3 plugin/tests/run.py test_kalevala_depth_run`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] tests first, then kalevala.py reads the live knobs: k in step, share(p), caps_max in the capabilities writer, the stage model on the exam run command  <- CURRENT
2. [ ] step calls kalevala_stack.tick at depth 3 or more inside its deadline; status prints kalevala_journal.lines and across, step --dry-run prints the projection
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:14:02Z created
- 2026-11-19T06:20:25Z set depends_on=['T-5336', 'T-5018', 'T-3265', 'T-5330']
- 2026-11-26T01:51:22Z batched into T-6796
## Follow-ups captured
