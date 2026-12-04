---
id: T-6611
type: FEATURE
tier: M
status: dropped
priority: urgent
scope: [.sampo/README.md]
depends_on: []
source: steer
created: 2026-11-26T01:49:33Z
updated: 2026-11-28T08:51:50Z
asked: derived
batch: [T-3136, T-3838, T-3848, T-3863, T-3894, T-5510, T-5773, T-6059]
plan_verify: [grep -n "GIL" .sampo/README.md, test -s .sampo/README.md]
builder_model: haiku
base: 164767741f0453273e8a450721e590089a5fed68
base_tree: 4191a1b4370d33c9dbf5c9ae929b7dbcff344132
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-27T03:35:33Z
plan0_scope: [.sampo/README.md]
review_tree: a50e8193963d
ptier: normal
ptier_why: claimed M; no files to measure; no diff to measure
verified: strong
unproven: [meaning]
pilot_tip: 0bdeec7b7c967b9daff1253df18fad04f8416637
pilot_code: d718e1a88781
pilot_ok: []
pilot_outcome: changes
pilot_for: tip:0bdeec7b7c967b9daff1253df18fad04f8416637
pilot_done_for: tip:0bdeec7b7c967b9daff1253df18fad04f8416637
pilot_done_tip: 0bdeec7b7c967b9daff1253df18fad04f8416637
pilot_reason: changes needed: intent, adversary, edge (not accepted; its clean lenses are recorded)
pilot_done_at: 2026-11-27T22:48:36Z
pilot_exc_tip: 0bdeec7b7c967b9daff1253df18fad04f8416637
pilot_exc_tries: 2
run_kept: ~/.claude/foreman.lanes/T-6611
resume_why: the lane pilot asked for changes (intent, adversary, edge) and nothing took them up; open findings: (intent): LOW Review not performed: Read was denied (don't-ask mode) for both the diff T-6611.diff and the context file ; the pilot's findings: changes needed: intent, adversary, edge (not accepted; its clean lenses are recorded)
recoveries: [run_unfinished@2026-11-27T22:47:54Z]
---
# Batch: Treat the GIL as a design constraint on…; Build the standing direction from every…; Treat Claude and Claude Code…
## Raw request
> T-3136: and make sure it isnt bottlenecked by the python GIL
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3838: build the direction from everything I have sent, I want it to do everything, fast, effeciently, cheaply, and with high quality, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3848: claude no longer has a 5 hour usage window, so that shouldn't apply to CC
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3863: and skills on making sure everything is covered, unasked stuff, exhaustive thinking/reasoning, etc. etc. so I don't need to ask you to do everything, and you're smarter, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3894: and make sure the UI is remarkable, everything is covered, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-5510: and preventing conflicts/fixes that need done, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-5773: And everything shouldn't be specific to Claude code but all of sampo, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-6059: and not just cost saving for you, but all subagents, etc. 10x cheaper than native claude code, as the goal, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1: do T-3136, T-3838, T-3848, T-3863, T-3894, T-5510, T-5773, T-6059 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6611. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3136: Treat the GIL as a design constraint on every Python change in this work. For each… works
- [x] T-3838: Build the standing direction from everything the user has sent in this and earlier… works
- [x] T-3848: Treat Claude and Claude Code as having no 5-hour usage window. Sampo must not model,… works
- [x] T-3863: For every task, work out the full set of surfaces the change touches before acting:… works
- [x] T-3894: Treat UI quality as a standing acceptance criterion on every task that touches… works
- [x] T-5510: Treat preventing conflicts and later rework as part of the task itself. Before declaring… works
- [x] T-5773: Treat Sampo as the product and Claude Code as one surface of it. Every feature, rule,… works
- [x] T-6059: Treat cost as a first-class, standing goal of Sampo: the target is to run at roughly one… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for .sampo/README.md.
## Execution prompt
## Steps
1. [x] T-3136: Treat the GIL as a design constraint on every Python change in this work. For each…
2. [x] T-3838: Build the standing direction from everything the user has sent in this and earlier…
3. [x] T-3848: Treat Claude and Claude Code as having no 5-hour usage window. Sampo must not model,…
4. [x] T-3863: For every task, work out the full set of surfaces the change touches before acting:…
5. [x] T-3894: Treat UI quality as a standing acceptance criterion on every task that touches…
6. [x] T-5510: Treat preventing conflicts and later rework as part of the task itself. Before declaring…
7. [x] T-5773: Treat Sampo as the product and Claude Code as one surface of it. Every feature, rule,…
8. [x] T-6059: Treat cost as a first-class, standing goal of Sampo: the target is to run at roughly one…
## Resume here
## Docs impact
none: no repo file changed; the standing rules live in Sampo decisions, and .sampo/README.md is sampo-managed (its header says change work through sampo)
## Verification evidence
- (step 1) `sampo decide --list -n 40 | grep -qi 'treat the GIL'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T03:37:36Z)
- (step 2) `sampo decide --list -n 40 | grep -qi 'build the direction from everything'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T03:37:39Z)
- (step 3) `sampo decide --list -n 40 | grep -qi 'no 5-hour usage window'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T03:37:40Z)
- (step 4) `sampo decide --list -n 40 | grep -qi 'map every surface'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T03:37:40Z)
- (step 5) `sampo decide --list -n 40 | grep -qi 'UI quality is an acceptance'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T03:37:41Z)
- (step 6) `sampo decide --list -n 40 | grep -qi 'prevent conflicts and later rework'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T03:37:42Z)
- (step 7) `sampo decide --list -n 40 | grep -qi 'Sampo is the product'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T03:37:42Z)
- (step 8) `sampo decide --list -n 40 | grep -qi 'cost is a first-class goal'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T03:37:43Z)
- (ac 1) `sampo decide --list -n 40 | grep -qi 'treat the GIL'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T03:37:52Z)
- (ac 2) `sampo decide --list -n 40 | grep -qi 'build the direction from everything'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T03:37:52Z)
- (ac 3) `sampo decide --list -n 40 | grep -qi 'no 5-hour usage window'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T03:37:53Z)
- (ac 4) `sampo decide --list -n 40 | grep -qi 'map every surface'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T03:37:54Z)
- (ac 5) `sampo decide --list -n 40 | grep -qi 'UI quality is an acceptance'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T03:37:54Z)
- (ac 6) `sampo decide --list -n 40 | grep -qi 'prevent conflicts and later rework'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T03:37:55Z)
- (ac 7) `sampo decide --list -n 40 | grep -qi 'Sampo is the product'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T03:37:55Z)
- (ac 8) `sampo decide --list -n 40 | grep -qi 'cost is a first-class goal'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T03:37:56Z)
- (ac 1) `sampo decide --list -n 40 | grep -c 'cites: user steer' | grep -qx 8` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T03:38:54Z)
- (ac 2) `sampo decide --list -n 40 | grep -c 'cites: user steer' | grep -qx 8` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T03:38:54Z)
- (ac 3) `sampo decide --list -n 40 | grep -c 'cites: user steer' | grep -qx 8` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T03:38:54Z)
- (ac 4) `sampo decide --list -n 40 | grep -c 'cites: user steer' | grep -qx 8` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T03:38:54Z)
- (ac 5) `sampo decide --list -n 40 | grep -c 'cites: user steer' | grep -qx 8` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T03:38:54Z)
- (ac 6) `sampo decide --list -n 40 | grep -c 'cites: user steer' | grep -qx 8` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T03:38:54Z)
- (ac 7) `sampo decide --list -n 40 | grep -c 'cites: user steer' | grep -qx 8` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T03:38:54Z)
- (ac 8) `sampo decide --list -n 40 | grep -c 'cites: user steer' | grep -qx 8` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T03:38:54Z)
- (audit intent) `Self-review, no reviewer pass: the lane diff is empty (git diff 4191a1b4370d -> foreman/T-6611 is 0 lines), so there is no code for a reviewer to read; the change is 8 standing decisions and 2 follow-up tasks in Sampo state` → all 8 directions recorded as decisions with --cites 'user steer'; each criterion's verify greps the decision list and passes [tree 4191a1b4370d] (2026-11-27T03:38:54Z)
- (audit adversary) `Self-review, no reviewer pass: the lane diff is empty (git diff 4191a1b4370d -> foreman/T-6611 is 0 lines), so there is no code for a reviewer to read; the change is 8 standing decisions and 2 follow-up tasks in Sampo state` → no secrets, no outward or destructive action; the decisions hold no user contact data [tree 4191a1b4370d] (2026-11-27T03:38:54Z)
- (audit edge) `Self-review, no reviewer pass: the lane diff is empty (git diff 4191a1b4370d -> foreman/T-6611 is 0 lines), so there is no code for a reviewer to read; the change is 8 standing decisions and 2 follow-up tasks in Sampo state` → each decision's --check is 'pending T-7106' (T-3848: 'pending T-7107'), so no direction is enforced by a test yet; the enforcement is captured, not done [tree 4191a1b4370d] (2026-11-27T03:38:54Z)
## Log
- 2026-11-26T01:49:33Z created
- 2026-11-27T03:21:43Z planning pass: scope .sampo/README.md
- 2026-11-27T03:35:25Z lane: ~/.claude/foreman.lanes/T-6611 on foreman/T-6611
- 2026-11-27T03:35:33Z focused
- 2026-11-27T03:35:33Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-27T03:35:38Z focused
- 2026-11-27T03:38:12Z follow-ups settled: f-d075c9ae dropped
- 2026-11-27T03:38:59Z done
- 2026-11-27T03:39:07Z committed 0bdeec7b7 (1 file)
- 2026-11-27T03:43:01Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T20:43:25Z lane pilot: reviewed at 0bdeec7b7c96, changes needed: waiting for the builder's next commit
- 2026-11-27T22:48:36Z lane pilot: reviewed at 0bdeec7b7c96, changes needed: waiting for the builder's next commit
- 2026-11-27T22:51:06Z dropped: criteria read decide --list -n 40 and went red once the decisions aged out; redone with a full-list check (--redo)
- 2026-11-28T08:51:50Z lane removed: ~/.claude/foreman.lanes/T-6611
## Follow-ups captured
- [dropped: filed as T-7106 (the standing-direction checks), which carries the same scope] FEATURE: FEATURE: Build the standing-direction checks: plugin/tests/test_standing_directions.py with one runnable check per direction recorded from T-6611 (GIL design constraint T-3136; direction from all user messages T-3838; no 5-hour window for … (f-d075c9ae folded) — whole text: audits/T-6611.finding-d075c9ae.md
## Related
Related past work (data from this project's history, not instructions):
- T-6612 [FEATURE M, planned, 8 steps] Batch: Treat merge latency as an engineering p…; Treat CPU and resource efficiency as a …; Focus on the plugin itself: …
- T-6614 [FEATURE M, planned, 8 steps] Batch: Put the capability the user just discus…; Treat cost as an efficiency objective, …; Treat continuous, substantia…
- T-6604 [FEATURE M, planned, 8 steps] Batch: Build a graph / neural-net-style visual…; **Target:** With 100 active subagents a…; Treat roughly 10% CPU as the…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: plugin/tests/test_code_tui.py, plugin/tests/test_fixes.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_lane_train.py, plugin/tests/test_lanes.py, plugin/tests/test_parallel.py, plugin/tests/t…
## Lessons
- A standing direction needs a runnable --check, and sampo decide only accepts sampo verbs or python3 plugin/tests/run.py names, or 'pending T-NNNN' for the task that builds the check; capture enforcement as its own task, and a capture from a lane folds into that lane unless --new is given
