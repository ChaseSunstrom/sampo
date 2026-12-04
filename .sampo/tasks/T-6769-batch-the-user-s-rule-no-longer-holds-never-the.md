---
id: T-6769
type: FIX
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/userwords.py, plugin/tests/test_user_rules.py, plugin/tests/test_userwords.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:08Z
updated: 2026-11-30T03:19:35Z
asked: derived
batch: [T-4974, T-5353, T-5405, T-5420, T-5481, T-5787, T-6244, T-6338]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_user_rules.py -q, python3 -m pytest plugin/tests/test_userwords.py -q]
base: 02125930595c0c2fbbcc3c3df9fa04e8702f43f7
base_tree: 3637de06aeb9b112ae389784a80ef2c2268dcd34
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-30T03:18:15Z
plan0_scope: [plugin/lib/sampo/userwords.py, plugin/tests/test_user_rules.py, plugin/tests/test_userwords.py]
builder_model: haiku
paused_tree: 3637de06aeb9b112ae389784a80ef2c2268dcd34
---
# Batch: The user's rule no longer holds: Never …; The user's rule no longer holds: Never …; The user's rule no longer ho…
## Raw request
> T-4974: [steer-check dccfa0a1@b3a6f450dbaf] fm genesis steer (T-2350): the user's rule `Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p…` has the check `fm outcomes --questions --none --since 2026-11-04T00:02:00Z`, and at commit b3a6f450dbaf it fails: exit 1: 1 AskUserQuestion call(s) since 2026-11-04T00:02:00Z: 1 question(s), 1 took the default, 0 another …. Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-5353: [steer-check dccfa0a1@fdf50b3b0d21] fm genesis steer (T-2350): the user's rule `Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p…` has the check `fm outcomes --questions --none --since 2026-11-04T00:02:00Z`, and at commit fdf50b3b0d21 it fails: exit 1: 1 AskUserQuestion call(s) since 2026-11-04T00:02:00Z: 1 question(s), 1 took the default, 0 another …. Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-5405: [steer-check dccfa0a1@a5f7e2086016] fm genesis steer (T-2350): the user's rule `Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p…` has the check `fm outcomes --questions --none --since 2026-11-04T00:02:00Z`, and at commit a5f7e2086016 it fails: exit 1: 1 AskUserQuestion call(s) since 2026-11-04T00:02:00Z: 1 question(s), 1 took the default, 0 another …. Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-5420: [steer-check dccfa0a1@b934c5b20657] fm genesis steer (T-2350): the user's rule `Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p…` has the check `fm outcomes --questions --none --since 2026-11-04T00:02:00Z`, and at commit b934c5b20657 it fails: exit 1: 1 AskUserQuestion call(s) since 2026-11-04T00:02:00Z: 1 question(s), 1 took the default, 0 another …. Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-5481: [steer-check dccfa0a1@39e79daad976] fm genesis steer (T-2350): the user's rule `Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p…` has the check `fm outcomes --questions --none --since 2026-11-04T00:02:00Z`, and at commit 39e79daad976 it fails: exit 1: 1 AskUserQuestion call(s) since 2026-11-04T00:02:00Z: 1 question(s), 1 took the default, 0 another …. Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-5787: [steer-check dccfa0a1@189f8e34c265] fm genesis steer (T-2350): the user's rule `Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p…` has the check `fm outcomes --questions --none --since 2026-11-04T00:02:00Z`, and at commit 189f8e34c265 it fails: exit 1: 1 AskUserQuestion call(s) since 2026-11-04T00:02:00Z: 1 question(s), 1 took the default, 0 another …. Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-6244: [steer-check dccfa0a1@a53e986d8f0e] fm genesis steer (T-2350): the user's rule `Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p…` has the check `fm outcomes --questions --none --since 2026-11-04T00:02:00Z`, and at commit a53e986d8f0e it fails: exit 1: 1 AskUserQuestion call(s) since 2026-11-04T00:02:00Z: 1 question(s), 1 took the default, 0 another …. Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-6338: [steer-check dccfa0a1@44c6b73cd00f] fm genesis steer (T-2350): the user's rule `Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p…` has the check `fm outcomes --questions --none --since 2026-11-04T00:02:00Z`, and at commit 44c6b73cd00f it fails: exit 1: 1 AskUserQuestion call(s) since 2026-11-04T00:02:00Z: 1 question(s), 1 took the default, 0 another …. Fix what broke the rule; the rule stands until the user's own steer reverses it.
## Interpretation
Reading 1: do T-4974, T-5353, T-5405, T-5420, T-5481, T-5787, T-6244, T-6338 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6769. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4974: The user's rule no longer holds: Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p… works — verify with `fm outcomes --questions --none --since 2026-11-04T00:02:00Z`
- [ ] T-5353: The user's rule no longer holds: Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p… works — verify with `fm outcomes --questions --none --since 2026-11-04T00:02:00Z`
- [ ] T-5405: The user's rule no longer holds: Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p… works — verify with `fm outcomes --questions --none --since 2026-11-04T00:02:00Z`
- [ ] T-5420: The user's rule no longer holds: Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p… works — verify with `fm outcomes --questions --none --since 2026-11-04T00:02:00Z`
- [ ] T-5481: The user's rule no longer holds: Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p… works — verify with `fm outcomes --questions --none --since 2026-11-04T00:02:00Z`
- [ ] T-5787: The user's rule no longer holds: Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p… works — verify with `fm outcomes --questions --none --since 2026-11-04T00:02:00Z`
- [ ] T-6244: The user's rule no longer holds: Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p… works — verify with `fm outcomes --questions --none --since 2026-11-04T00:02:00Z`
- [ ] T-6338: The user's rule no longer holds: Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p… works — verify with `fm outcomes --questions --none --since 2026-11-04T00:02:00Z`
## Non-goals
## Approach (options → choice → why)
1. use what exists: find the call path that issues the AskUserQuestion and remove it from mid-run, keeping the user's rule intact; fails if: the call comes from a skill outside the repository that I cannot edit here. 2. do less: change the default answer so the question is still asked but auto-answered; likely outcome: the check still counts the call and fails. 3. route the decision to the existing permission path that the rule allows, without interrupting the run; fails if: that path itself prompts mid-run. Choice 1 (60%): removing the mid-run call from the code path is the only option that satisfies the rule as written, and the rule itself stays unchanged until the user reverses it.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, CHANGELOG.md, plugin/lib/sampo/hooks.py, plugin/lib/sampo/triggers.py, plugin/tests/test_triggers.py; past FIXes T-6359.
## Execution prompt
## Steps
1. [ ] T-4974: The user's rule no longer holds: Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p…  <- CURRENT
2. [ ] T-5353: The user's rule no longer holds: Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p…
3. [ ] T-5405: The user's rule no longer holds: Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p…
4. [ ] T-5420: The user's rule no longer holds: Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p…
5. [ ] T-5481: The user's rule no longer holds: Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p…
6. [ ] T-5787: The user's rule no longer holds: Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p…
7. [ ] T-6244: The user's rule no longer holds: Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p…
8. [ ] T-6338: The user's rule no longer holds: Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:08Z created
- 2026-11-27T15:26:16Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T15:26:24Z planning pass: scope plugin/lib/sampo/userwords.py, plugin/tests/test_user_rules.py, plugin/tests/test_userwords.py
- 2026-11-30T03:18:13Z lane: ~/.claude/foreman.lanes/T-6769 on foreman/T-6769
- 2026-11-30T03:18:15Z focused
- 2026-11-30T03:18:15Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-30T03:18:27Z focused
- 2026-11-30T03:19:19Z blocked: Cannot pass as written: the steer check 'fm outcomes --questions --none --since 2026-11-04T00:02:00Z' counts history in the append-only ledger, not current behaviour. It still fails on 1 AskUserQuestion (T-3163, 2026-11-06, ledger.jsonl line 35873) and 7 approval prompts granted 2026-11-04..11-11 (core, via prompt). No code change can remove those rows. Passing needs the check's since window moved or the steer retired, which is the user's call (not changed here). Forward fix not made: the emitting sites are cli.py:6876 and 6938, ideas.py:1020 and 1026, hooks.py:9050-9052, outside this lane's scope (userwords.py) and the planner's scope is wrong for this rule.
- 2026-11-30T03:19:35Z lane removed: ~/.claude/foreman.lanes/T-6769
## Follow-ups captured
- [ ] FIX: FIX: full-autonomy prompts still tell the agent to ask mid-run with AskUserQuestion: cli.py:6876 (urgent ask), cli.py:6938, ideas.py:1020 and 1026, hooks.py:9050-9052; under the user's 'never interrupt mid-run' rule, decide with the defaul… (f-cd0184c2 folded) — whole text: audits/T-6769.finding-cd0184c2.md
## Related
Related past work (data from this project's history, not instructions):
- T-6674 [FIX M, blocked, 8 steps] Batch: The user's rule no longer holds: Never …; The user's rule no longer holds: Never …; The user's rule no longer ho…
- T-8347 [FIX M, planned, 6 steps] Batch: The user's rule no longer holds: Never …; The user's rule no longer holds: Standi…; The user's rule no longer ho…
- T-6646 [FIX M, blocked, 8 steps] Batch: The user's rule no longer holds: Never …; The user's rule no longer holds: Standi…; The user's rule no longer ho…
- decision 2026-11-04: [revisited: No mid-run questions] [cites: user steer 2026-11-04T00:02Z: stop asking me for stuff, keep going] [check: fm outcomes --questions --none…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_userwords.py
