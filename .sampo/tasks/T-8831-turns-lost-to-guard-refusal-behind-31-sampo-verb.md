---
id: T-8831
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T13:22:15Z
updated: 2026-12-03T18:41:24Z
asked: derived
---
# Turns lost to guard_refusal behind 31 sampo verbs, most Write: 617 in a day
## Raw request
> Turns lost to guard_refusal behind 31 sampo verbs, most Write: 617 in a day
## Interpretation
Reading 1 (chosen): this capture is selfcheck.turn_waste_fix's daily filing for the guard_refusal cause (31 tool/verb names, 617 turns in a day). Three defects make it recur and name no culprit: (a) it files a new capture each day while the earlier one is still open (T-8831, T-9445, T-10041, T-10391 all open or dropped duplicates of one cause); (b) its title names the most-lost tool ('most Write', 'most Bash') or a mix of tool and verb names called 'sampo verbs', never the guard category or rule that refused, so a builder cannot act on it; (c) the ledger row's gap holds only the category (core, brief), not the rule (core:interpreter-code-driving-fm, brief:path-py). The probe-session rows that inflated 2026-11-30 are already excluded (T-8414), so what remains is real sessions: today about 270 refusals, mostly category core (interpreter code driving Sampo modules) and brief (an Edit or Write with no active task). Reading 2 (ruled out): weaken or loosen guard rules to cut the count; the guard refusing is the guard working, and no category here is ours to relax without the user, so the fix is to make the cause legible and filed once, then fix the top avoidable rule on its own evidence.
## Assumptions (confidence)
## Acceptance criteria
- [ ] turn_waste_fix files no second capture for a cause while an earlier capture of it (title starting 'Turns lost to <cause> behind') is still open: it returns a Hit whose action escalates the open one — verify with `python3 -m unittest plugin.tests.test_turns_lost -k T8831_open 2>&1 | grep -qx OK`
- [ ] a guard_refusal row logged from the PreToolUse hook carries the refusing rule in its gap, and the filed title names the top rule (not a tool name such as Write or Bash) — verify with `python3 -m unittest plugin.tests.test_turns_lost -k T8831_rule 2>&1 | grep -qx OK`
- [ ] cost turn-waste ranking per cause lists guard_refusal by rule, most first, so sampo cost --turns shows the top refusing rule — verify with `python3 -m unittest plugin.tests.test_turns_lost -k T8831_rank 2>&1 | grep -qx OK`
- [ ] existing turn-waste tests still pass — verify with `python3 -m unittest plugin.tests.test_turns_lost plugin.tests.test_targets 2>&1 | tail -1 | grep -qx OK`
## Non-goals
## Approach (options → choice → why)
Option 1: file once and name the rule: log the guard rule in the turn_waste row's gap, make the guard_refusal class key on that rule so the title reads 'behind N guard rules, most core:interpreter-code-driving-fm', and have turn_waste_fix escalate (sampo task escalate) an open capture of the same cause instead of filing another; likely outcome: one standing capture per cause with an actionable name, duplicates stop, small diff in core.log_turn_waste, hooks.py line 5581, cost.turn_waste_rank and selfcheck.turn_waste_fix. Option 2: use-what-exists: reuse targets.open_capture and the escalate path the firm targets already use (T-9063), and the gap field the ledger already carries; likely outcome: this is Option 1 done with no new store. Option 3: do-less: only cap the filing at once per week per cause; fails if: the title still names a tool, so the one capture a week is as unactionable as today's and the real top rule is never fixed. Option 4: raise TURN_WASTE_FIX_AT so guard refusals never file; fails if: the real 200-430 daily refusals of real sessions then go unseen, hiding a genuine cost the user asked to cut. Choice 1+2 (80%): smallest change that stops the duplicates and makes the next capture say which rule to fix; then one bounded look at the top rule from the new ranking.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing tests first in plugin/tests/test_turns_lost.py (names containing T8831_open, T8831_rule, T8831_rank): open-capture escalation, rule in gap and title, per-rule ranking; run only those with -k  <- CURRENT
2. [ ] Make them pass: pass block.rule as the gap in hooks.py guard_refusal call (fall back to the category), rank guard_refusal by gap in cost.turn_waste_rank/turn_waste_classes, and build the title from the top rule in selfcheck.turn_waste_fix; reuse targets.open_capture style matching on the 'Turns lost to <cause> behind' prefix and escalate instead of capture
3. [ ] Read the new ranking on the real ledger (sampo cost --turns): take the top avoidable rule and either fix its refusal text or classification with a test, or log in the task why it is the guard working as intended; capture any other rule as its own task; then the full gates once at close
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 -m unittest plugin.tests.test_turns_lost -k T8831_open 2>&1 | grep -qx OK` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-03T18:39:34Z)
- (ac 2) `python3 -m unittest plugin.tests.test_turns_lost -k T8831_rule 2>&1 | grep -qx OK` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-03T18:39:34Z)
- (ac 3) `python3 -m unittest plugin.tests.test_turns_lost -k T8831_rank 2>&1 | grep -qx OK` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-03T18:39:34Z)
- (ac 4) `python3 -m unittest plugin.tests.test_turns_lost plugin.tests.test_targets 2>&1 | tail -1 | grep -qx OK` → exit 0 · (no output) [ran] [world c30dcdb9a4] (2026-12-03T18:39:34Z)
- (ac 1) `python3 -m unittest plugin.tests.test_turns_lost -k T8831_open 2>&1 | grep -qx OK` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-03T18:41:23Z)
- (ac 2) `python3 -m unittest plugin.tests.test_turns_lost -k T8831_rule 2>&1 | grep -qx OK` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-03T18:41:24Z)
- (ac 3) `python3 -m unittest plugin.tests.test_turns_lost -k T8831_rank 2>&1 | grep -qx OK` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-03T18:41:24Z)
- (ac 4) `python3 -m unittest plugin.tests.test_turns_lost plugin.tests.test_targets 2>&1 | tail -1 | grep -qx OK` → exit 0 · (no output) [ran] [world c30dcdb9a4] (2026-12-03T18:41:24Z)
## Log
- 2026-11-30T13:22:15Z created
- 2026-12-03T18:38:41Z set tier=M
## Follow-ups captured
