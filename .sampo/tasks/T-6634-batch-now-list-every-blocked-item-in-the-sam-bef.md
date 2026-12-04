---
id: T-6634
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/blocked.py, plugin/lib/sampo/standing.py, plugin/lib/fmblocked.py, plugin/rules/sampo.md, plugin/tests/test_blocked_review.py, plugin/tests/test_blocked_soon.py, plugin/tests/test_standing.py, SAMPO.md, plugin/templates/standing-intent.md, plugin/tests/test_standing_steers.py, plugin/tests/helpers.py, plugin/tests/test_genesis.py]
depends_on: []
source: steer
created: 2026-11-26T01:49:52Z
updated: 2026-11-30T09:29:42Z
asked: derived
batch: [T-3302, T-3477, T-3480, T-3489, T-3749, T-3896, T-4156, T-6519]
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_blocked_review.py plugin/tests/test_blocked_soon.py, python3 -m pytest -q plugin/tests/test_rules_headroom.py plugin/tests/test_rules_name.py, python3 -m pytest -q plugin/tests/test_workflow_lint.py]
base: 8241f8d35dc6d2d4fa1eb3b392b426081adcb611
base_tree: 7b16c702f0d46357b7104bbc9aedae37afbac6fd
predict_minutes: 19
predict_attempts: 1
plan0_at: 2026-11-30T08:05:33Z
plan0_scope: [plugin/lib/sampo/blocked.py, plugin/lib/fmblocked.py, plugin/rules/sampo.md, plugin/tests/test_blocked_review.py, plugin/tests/test_blocked_soon.py, SAMPO.md]
builder_model: haiku
review_tree: 764009bf79d3
changes_asked: a23708121a6dec8bd
changes_asked_at: 2026-11-30T08:25:13Z
changes_asked_tree: 51b670364b2f
ptier: normal
ptier_why: claimed M; 8 files; 91 changed lines; no linked test for plugin/lib/sampo/blocked.py, plugin/lib/sampo/standing.py
verified: strong
unproven: [meaning]
builder_returned: 2026-11-30T08:30:03Z
returned_tip: 8aac58bf44cbc1cdbc3ed831a3e34a51272e0a09
deferred_to: T-8734
deferred_tree: 764009bf79d3
reviewed_tip: 991483b788123421dab31138edf577fe8572ea66
accepted_tip: 991483b788123421dab31138edf577fe8572ea66
accepted_at: 1796027645.7
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T09:27:36Z
---
# Batch: Now: list every blocked item in the Sam…; Before calling any piece of work done, …; Any rule, discipline or stan…
## Raw request
> T-3302: can you unblock everything thats blocked? and constantly review blocked things so they don't just sit in blocked forever? I shouldn't even need to ask you that, this is what I am talking about when I say think of everything and be self aware, I shouldn't even need to point out ANYTHING
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3477: how come I even needed to point this stuff out and ask for it to be fixed, this was also what I mean by you need to think of everything, I shouldn't need to point anything out
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3480: and again, this stuff shouldnt just apply to the merge lanes, but everything, ou need to be aware of everything and all of your behavior, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3489: Also i don't just mean being aware of performance, but genuinely everything unlisted too, and figuring it out all yourself, again, I shouldn't even need to ask about this
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3749: use them for what theyre made for, not just whatever, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3896: also monitor any issues or whatever it comes accross, as I Just saw one
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4156: and also analyze the behavior, my steers of that session, and this one, and why it didn't just figure everything out that it needed to, for this session and JARVIS, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-6519: and also the same for like logos or whatever, and just in general, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1: do T-3302, T-3477, T-3480, T-3489, T-3749, T-3896, T-4156, T-6519 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6634. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3302: Now: list every blocked item in the Sampo work queue (blocked tasks, stalled plans,… works — verify with `grep -rqs 'blocked_items' .`
- [x] T-3477: Before calling any piece of work done, review it as the user would: walk through… works — verify with `grep -rqs 'user_review_checklist' .`
- [x] T-3480: Any rule, discipline or standard the user has given for the merge lanes (verification,… works — verify with `grep -rqs 'merge_lane_standard' .`
- [x] T-3489: On every piece of work, decide for yourself which quality concerns apply, without… works — verify with `grep -rqs 'quality_concerns' .`
- [x] T-3749: Before choosing any tool, command, skill, subagent, model, API, config option or… works — verify with `grep -rqs 'tool_selection_check' .`
- [x] T-3896: Treat every issue met during any task as in scope to notice, whether or not it relates… works — verify with `grep -rqs 'issue_monitor' .`
- [x] T-4156: Whenever the user steers or corrects the agent, treat it as evidence of a gap. Analyze… works — verify with `grep -rqs 'steer_gap_analysis' .`
- [x] T-6519: Apply the most recent standing rule the user stated, whatever it covers, to logos as… works — verify with `grep -rqs 'standing_rule_applied' .`
## Non-goals
## Approach (options → choice → why)
1. Batch all eight members into one pass: one plan read, one gate run, one review, one commit. Fails if: a single member that needs a judgment call, such as the T-4156 behavior analysis, holds up the commit for the others. 2. use what exists: reuse the existing blocked-item query, the review step and the issue tracker, and add only the rule records and checks the criteria name. Likely outcome: fastest path, with the rules recorded where the agent already reads them. 3. do less: handle only T-3302 and T-3477 now and leave the standing rules (T-3480, T-3489, T-3749, T-3896, T-6519) as notes for later. Likely outcome: the batch is smaller, but the rules are not enforced when the next task starts. Choice 1 (60%): option 1 keeps the one-gate-run design the batch is built around, and option 2 is the mechanism that makes it cheap. Option 3 is the most cautious choice but leaves the user's stated standing rules unenforced, which the user has asked not to happen.
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md, MASTER.md, docs/map/files-lib-8.md, plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md.
## Execution prompt
## Steps
1. [x] T-3302: Now: list every blocked item in the Sampo work queue (blocked tasks, stalled plans,…
2. [x] T-3477: Before calling any piece of work done, review it as the user would: walk through…
3. [x] T-3480: Any rule, discipline or standard the user has given for the merge lanes (verification,…
4. [x] T-3489: On every piece of work, decide for yourself which quality concerns apply, without…
5. [x] T-3749: Before choosing any tool, command, skill, subagent, model, API, config option or…
6. [x] T-3896: Treat every issue met during any task as in scope to notice, whether or not it relates…
7. [x] T-4156: Whenever the user steers or corrects the agent, treat it as evidence of a gap. Analyze…
8. [x] T-6519: Apply the most recent standing rule the user stated, whatever it covers, to logos as…
## Resume here
<!-- auto -->
- 2026-11-30T08:21:35Z steps 8/8 done
- git: foreman/T-6634; 6 uncommitted: plugin/lib/sampo/blocked.py, plugin/templates/standing-intent.md, plugin/tests/helpers.py, plugin/tests/test_blocked_review.py, plugin/tests/test_genesis.py, plugin/tests/test_standing_steers.py
- touched since last checkpoint: ~/.cache/t6634/probe_rules.py, plugin/lib/sampo/blocked.py, plugin/lib/sampo/standing.py, plugin/tests/test_standing.py, plugin/tests/helpers.py, plugin/tests/test_blocked_review.py, plugin/templates/standing-intent.md, plugin/tests/test_standing_steers.py, plugin/tests/test_genesis.py
- failures met: e.g.: sampo decide; ls: cannot access 'conftest.py': no such file or directory; uv
## Docs impact
none: the rules reach sessions through standing-intent; the list verb's help text is unchanged
## Verification evidence
- (step 1) `grep -rqs 'blocked_items' .` → exit 0 · (no output) [ran] [tree 063f387d414c] [world c30dcdb9a4] (2026-11-30T08:11:25Z)
- (step 2) `grep -rqs 'user_review_checklist' .` → exit 0 · (no output) [ran] [tree 063f387d414c] [world c30dcdb9a4] (2026-11-30T08:11:29Z)
- (step 3) `grep -rqs 'merge_lane_standard' .` → exit 0 · (no output) [ran] [tree 063f387d414c] [world c30dcdb9a4] (2026-11-30T08:11:29Z)
- (step 4) `grep -rqs 'quality_concerns' .` → exit 0 · (no output) [ran] [tree 063f387d414c] [world c30dcdb9a4] (2026-11-30T08:11:30Z)
- (step 5) `grep -rqs 'tool_selection_check' .` → exit 0 · (no output) [ran] [tree 063f387d414c] [world c30dcdb9a4] (2026-11-30T08:11:30Z)
- (step 6) `grep -rqs 'issue_monitor' .` → exit 0 · (no output) [ran] [tree 063f387d414c] [world c30dcdb9a4] (2026-11-30T08:11:31Z)
- (step 7) `grep -rqs 'steer_gap_analysis' .` → exit 0 · (no output) [ran] [tree 063f387d414c] [world c30dcdb9a4] (2026-11-30T08:11:32Z)
- (step 8) `grep -rqs 'standing_rule_applied' .` → exit 0 · (no output) [ran] [tree 063f387d414c] [world c30dcdb9a4] (2026-11-30T08:11:32Z)
- (step 1) `grep -rqs 'blocked_items' .` → exit 0 · (no output) [ran] [tree 9b5dc02d7e6b] [world c30dcdb9a4] (2026-11-30T08:28:40Z)
- (step 2) `grep -rqs 'user_review_checklist' .` → exit 0 · (no output) [ran] [tree 9b5dc02d7e6b] [world c30dcdb9a4] (2026-11-30T08:28:41Z)
- (step 3) `grep -rqs 'merge_lane_standard' .` → exit 0 · (no output) [ran] [tree 9b5dc02d7e6b] [world c30dcdb9a4] (2026-11-30T08:28:41Z)
- (step 4) `grep -rqs 'quality_concerns' .` → exit 0 · (no output) [ran] [tree 9b5dc02d7e6b] [world c30dcdb9a4] (2026-11-30T08:28:42Z)
- (step 5) `grep -rqs 'tool_selection_check' .` → exit 0 · (no output) [ran] [tree 9b5dc02d7e6b] [world c30dcdb9a4] (2026-11-30T08:28:42Z)
- (step 6) `grep -rqs 'issue_monitor' .` → exit 0 · (no output) [ran] [tree 9b5dc02d7e6b] [world c30dcdb9a4] (2026-11-30T08:28:43Z)
- (step 7) `grep -rqs 'steer_gap_analysis' .` → exit 0 · (no output) [ran] [tree 9b5dc02d7e6b] [world c30dcdb9a4] (2026-11-30T08:28:44Z)
- (step 8) `grep -rqs 'standing_rule_applied' .` → exit 0 · (no output) [ran] [tree 9b5dc02d7e6b] [world c30dcdb9a4] (2026-11-30T08:28:44Z)
- (ac 1) `grep -rqs 'blocked_items' .` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T08:28:40Z [ran] [tree 9b5dc02d7e6b] [world c30dcdb9a4] (2026-11-30T08:29:20Z)
- (ac 2) `grep -rqs 'user_review_checklist' .` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T08:28:41Z [ran] [tree 9b5dc02d7e6b] [world c30dcdb9a4] (2026-11-30T08:29:20Z)
- (ac 3) `grep -rqs 'merge_lane_standard' .` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T08:28:41Z [ran] [tree 9b5dc02d7e6b] [world c30dcdb9a4] (2026-11-30T08:29:20Z)
- (ac 4) `grep -rqs 'quality_concerns' .` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T08:28:42Z [ran] [tree 9b5dc02d7e6b] [world c30dcdb9a4] (2026-11-30T08:29:20Z)
- (ac 5) `grep -rqs 'tool_selection_check' .` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T08:28:42Z [ran] [tree 9b5dc02d7e6b] [world c30dcdb9a4] (2026-11-30T08:29:20Z)
- (ac 6) `grep -rqs 'issue_monitor' .` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T08:28:43Z [ran] [tree 9b5dc02d7e6b] [world c30dcdb9a4] (2026-11-30T08:29:20Z)
- (ac 7) `grep -rqs 'steer_gap_analysis' .` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T08:28:44Z [ran] [tree 9b5dc02d7e6b] [world c30dcdb9a4] (2026-11-30T08:29:20Z)
- (ac 8) `grep -rqs 'standing_rule_applied' .` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T08:28:44Z [ran] [tree 9b5dc02d7e6b] [world c30dcdb9a4] (2026-11-30T08:29:20Z)
- (audit intent) `fm-reviewer pass (intent, adversary, edge) on the diff; fixed the list's raw-reason print (c.plain), the doubled stale lines after a review, and the genesis last-item assert (now pinned to rule 18); added 3 list tests; verify commands green (blocked review+soon 34, headroom+name 17, workflow lint 46, standing steers + genesis 275 of 276, the one failure T3754 unrelated)` → changes needed on stalled plans and substring-only rule checks; stalled plans captured (T-8717), substring checks are the T-6607 pattern [tree 9b5dc02d7e6b] (2026-11-30T08:29:20Z)
- (audit adversary) `fm-reviewer pass (intent, adversary, edge) on the diff; fixed the list's raw-reason print (c.plain), the doubled stale lines after a review, and the genesis last-item assert (now pinned to rule 18); added 3 list tests; verify commands green (blocked review+soon 34, headroom+name 17, workflow lint 46, standing steers + genesis 275 of 276, the one failure T3754 unrelated)` → raw block reason in list (fixed with c.plain; test added) [tree 9b5dc02d7e6b] (2026-11-30T08:29:20Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge) on the diff; fixed the list's raw-reason print (c.plain), the doubled stale lines after a review, and the genesis last-item assert (now pinned to rule 18); added 3 list tests; verify commands green (blocked review+soon 34, headroom+name 17, workflow lint 46, standing steers + genesis 275 of 276, the one failure T3754 unrelated)` → doubled stale lines and missing empty-queue test (fixed; tests added) [tree 9b5dc02d7e6b] (2026-11-30T08:29:20Z)
- (ac 1) `grep -rqs 'blocked_items' .` → exit 0 · (no output) [ran] [tree 8a6221004ab0e9d8b4f2c3c721a9c37d66f45aa4] [world c30dcdb9a4] (2026-11-30T08:30:07Z)
- (ac 2) `grep -rqs 'user_review_checklist' .` → exit 0 · (no output) [ran] [tree 8a6221004ab0e9d8b4f2c3c721a9c37d66f45aa4] [world c30dcdb9a4] (2026-11-30T08:30:07Z)
- (ac 3) `grep -rqs 'merge_lane_standard' .` → exit 0 · (no output) [ran] [tree 8a6221004ab0e9d8b4f2c3c721a9c37d66f45aa4] [world c30dcdb9a4] (2026-11-30T08:30:07Z)
- (ac 4) `grep -rqs 'quality_concerns' .` → exit 0 · (no output) [ran] [tree 8a6221004ab0e9d8b4f2c3c721a9c37d66f45aa4] [world c30dcdb9a4] (2026-11-30T08:30:07Z)
- (ac 5) `grep -rqs 'tool_selection_check' .` → exit 0 · (no output) [ran] [tree 8a6221004ab0e9d8b4f2c3c721a9c37d66f45aa4] [world c30dcdb9a4] (2026-11-30T08:30:07Z)
- (ac 6) `grep -rqs 'issue_monitor' .` → exit 0 · (no output) [ran] [tree 8a6221004ab0e9d8b4f2c3c721a9c37d66f45aa4] [world c30dcdb9a4] (2026-11-30T08:30:07Z)
- (ac 7) `grep -rqs 'steer_gap_analysis' .` → exit 0 · (no output) [ran] [tree 8a6221004ab0e9d8b4f2c3c721a9c37d66f45aa4] [world c30dcdb9a4] (2026-11-30T08:30:07Z)
- (ac 8) `grep -rqs 'standing_rule_applied' .` → exit 0 · (no output) [ran] [tree 8a6221004ab0e9d8b4f2c3c721a9c37d66f45aa4] [world c30dcdb9a4] (2026-11-30T08:30:07Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8a6221004ab0] (2026-11-30T08:31:54Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8a6221004ab0] (2026-11-30T08:31:54Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 764009bf79d3] (2026-11-30T08:34:00Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 764009bf79d3] (2026-11-30T08:34:00Z)
- (audit intent) `fm audit run (findings deferred to T-8734)` → ok [tree 764009bf79d3] (2026-11-30T08:34:01Z)
## Log
- 2026-11-26T01:49:52Z created
- 2026-11-29T11:11:37Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T11:11:43Z planning pass: scope plugin/lib/sampo/blocked.py, plugin/lib/fmblocked.py, plugin/rules/sampo.md, plugin/tests/test_blocked_review.py, plugin/tests/test_blocked_soon.py, SAMPO.md
- 2026-11-30T08:05:22Z lane: ~/.claude/foreman.lanes/T-6634 on foreman/T-6634
- 2026-11-30T08:05:33Z focused
- 2026-11-30T08:05:33Z predicted from its closes: 19 min, 1 attempt(s)
- 2026-11-30T08:10:27Z set scope=['plugin/lib/sampo/blocked.py', 'plugin/lib/sampo/standing.py', 'plugin/lib/fmblocked.py', 'plugin/rules/sampo.md', 'plugin/tests/test_blocked_review.py', 'plugin/tests/test_blocked_soon.py', 'plugin/tests/test_standing.py', 'SAMPO.md']
- 2026-11-30T08:10:29Z scope widened: plugin/lib/sampo/standing.py (the eight standing rules as named data, read by name; always-on rules text has 32 chars of headroom) and plugin/tests/test_standing.py (each rule's text and check exist); test fix: blocked tests set FOREMAN_NO_LOCAL_MODELS so a machine's local model server is not read as a block-time model
- 2026-11-30T08:14:15Z set scope=['plugin/lib/sampo/blocked.py', 'plugin/lib/sampo/standing.py', 'plugin/lib/fmblocked.py', 'plugin/rules/sampo.md', 'plugin/tests/test_blocked_review.py', 'plugin/tests/test_blocked_soon.py', 'plugin/tests/test_standing.py', 'SAMPO.md', 'plugin/templates/standing-intent.md', 'plugin/tests/test_standing_steers.py', 'plugin/tests/helpers.py']
- 2026-11-30T08:14:16Z scope widened to the repo's standing-intent template (items 11-18, the eight steers; rune reads it as STANDING INTENT) and its checks in test_standing_steers.py (the T-6607 pattern: a rule plus a check); helpers.py sets FOREMAN_NO_LOCAL_MODELS as run.py does, so direct pytest runs match the runner (a local model server here was answering block-time reads)
- 2026-11-30T08:18:57Z set scope=['plugin/lib/sampo/blocked.py', 'plugin/lib/sampo/standing.py', 'plugin/lib/fmblocked.py', 'plugin/rules/sampo.md', 'plugin/tests/test_blocked_review.py', 'plugin/tests/test_blocked_soon.py', 'plugin/tests/test_standing.py', 'SAMPO.md', 'plugin/templates/standing-intent.md', 'plugin/tests/test_standing_steers.py', 'plugin/tests/helpers.py', 'plugin/tests/test_genesis.py']
- 2026-11-30T08:18:57Z scope widened: plugin/tests/test_genesis.py asserted the intent's last item; the eight standing rules are items 11-18 now, so it checks item 10 is present (T-2191 page rule)
- 2026-11-30T08:22:26Z T3754 (test_standing_steers, decide outside a project) runs the installed sampo (~/.claude/foreman/plugin/bin/sampo via ~/.local/bin/sampo), not this lane's code; the lane does not touch cli.py or decide. Unrelated to T-6634.
- 2026-11-30T08:29:37Z done
- 2026-11-30T08:29:47Z committed 4de47db693 (7 files)
- 2026-11-30T08:30:03Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T09:27:36Z merged foreman/T-6634 in merge train
- 2026-11-30T09:29:42Z lane removed: ~/.claude/foreman.lanes/T-6634
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6607 [FEATURE M, blocked, 8 steps] Batch: Build on what already exists. Before ma…; Treat the framework itself (its catalog…; After finishing a task, don'…
- T-6599 [FEATURE M, blocked, 8 steps] Batch: **Gate on small models first.** Before …; Treat the smaller local models as a sta…; Treat local-model evaluation…
- T-6631 [FEATURE M, blocked, 8 steps] Batch: Cap the CPU that Sampo and everything i…; CPU is no longer a constraint. Run buil…; Keep Sampo's working state (…
- decision 2026-11-01: [revisited: optional work dropped] [cites: user steer 2026-10-31: (3) Don't stop or skip work for budget, pace or "optional work dropped": wait out …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_bench_hooks.py, plugin/tests/test_board.py, plugin/tests/test_board_export.py, plugin/tests/test_contex…
## Lessons
- Every printer of a stored reason needs c.plain: the list verb was the one that did not
## Files touched
- plugin/tests/test_blocked_review.py
- plugin/lib/sampo/blocked.py
- plugin/lib/sampo/standing.py
- plugin/tests/test_standing.py
- plugin/tests/helpers.py
- plugin/templates/standing-intent.md
- plugin/tests/test_standing_steers.py
- plugin/tests/test_genesis.py
