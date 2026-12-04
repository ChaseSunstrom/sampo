---
id: T-6624
type: FEATURE
tier: M
status: blocked
priority: normal
scope: [plugin/tests/test_batch.py, plugin/tests/test_batch_T6632.py, plugin/tests/test_batch_edit.py, plugin/tests/test_finished_lanes_batch.py, plugin/tests/test_land_merged.py, plugin/tests/test_accept_batch.py]
depends_on: []
source: steer
created: 2026-11-26T01:49:44Z
updated: 2026-12-01T15:44:18Z
asked: derived
batch: [T-3203, T-3204, T-3218, T-3325, T-3769, T-3864, T-3873, T-4187]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_batch.py -q, python3 -m pytest plugin/tests/test_batch_edit.py -q, python3 -m pytest plugin/tests/test_land_merged.py -q]
lane: ~/.claude/foreman.lanes/T-6624
lane_branch: foreman/T-6624
base: be110f7518fcb2c35794613640d387305dd44732
base_tree: c2b75ba270a65cad8143aadc091bee53b0d70e23
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-30T11:55:21Z
plan0_scope: [plugin/tests/test_batch.py, plugin/tests/test_batch_T6632.py, plugin/tests/test_batch_edit.py, plugin/tests/test_finished_lanes_batch.py, plugin/tests/test_land_merged.py, plugin/tests/test_accept_batch.py]
lane_started: 2026-11-30T11:55:26Z
builder_model: haiku
paused_tree: c2b75ba270a65cad8143aadc091bee53b0d70e23
run_kept: ~/.claude/foreman.lanes/T-6624
parked_tip: be110f7518fcb2c35794613640d387305dd44732
---
# Batch: Merge every pending branch and pull req…; **Window:** For 2 hours from this messa…; Don't ask the user questions…
## Raw request
> T-3203: yes, merge everything, you don;t need to ask me, I already said you can do anything
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3204: I am going afk for 2 hours, so dont ask me anything, I approve everything already
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3218: I said stop asking me for things
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3325: I am going to be afk for 9 hours, so don't get stuck on anything, ask me questions, or sit idle again. get a ton of shit done, not just a few things.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3769: can you turn drive on, so you can keep working on massive performance/effeciency fixes
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3864: I am going afk, you're on your own now
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3873: I am going afk, you're on your own now
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4187: I am going AFK, so make sure you and JARVIS are fully auto, and self improving, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1: do T-3203, T-3204, T-3218, T-3325, T-3769, T-3864, T-3873, T-4187 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6624. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3203: Merge every pending branch and pull request in the current work, without asking for… works — verify with `python3 plugin/tests/run.py test_batch_T6624 -k T3203`
- [ ] T-3204: **Window:** For 2 hours from this message, work autonomously and don't ask the user… works — verify with `python3 plugin/tests/run.py test_batch_T6624 -k T3204`
- [ ] T-3218: Don't ask the user questions, for confirmations, for approvals, or for input during… works — verify with `python3 plugin/tests/run.py test_batch_T6624 -k T3218`
- [ ] T-3325: While the user is away (about 9 hours from this message), work autonomously the whole… works — verify with `python3 plugin/tests/run.py test_batch_T6624 -k T3325`
- [ ] T-3769: Drive mode is on for performance and efficiency work: keep working through the backlog… works — verify with `python3 plugin/tests/run.py test_batch_T6624 -k T3769`
- [ ] T-3864: The user is away and has handed over the work. Keep going on the current task and its… works — verify with `python3 plugin/tests/run.py test_batch_T6624 -k T3864`
- [ ] T-3873: Keep working on the current goal without waiting for the user. Don't stop to ask… works — verify with `python3 plugin/tests/run.py test_batch_T6624 -k T3873`
- [ ] T-4187: While the user is away, Sampo and JARVIS run fully autonomously. Don't pause for… works — verify with `python3 plugin/tests/run.py test_batch_T6624 -k T4187`
## Non-goals
## Approach (options → choice → why)
1. use what exists: reuse the existing drive and autonomy settings and the plan-read and gate-run commands already in run.py; fails if: the existing drive flag and gate hooks ignore per-task criteria, so a merge runs without its checks. 2. do less: only T-3203 and T-3204 (merge and the no-questions window), leaving the rest for later; likely outcome: most steering items stay open and the batch closes partial. 3. one batch with a per-id test name and -k runs for each member; fails if: one failing member blocks the shared commit. Choice 3 (62%): one plan read and one gate run serve all eight members; the per-member -k tests localize a shared gate failure.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, docs/map/files-lib-2.md; past FIXes T-7510, T-8283, T-8418.
## Execution prompt
## Steps
1. [ ] T-3203: Merge every pending branch and pull request in the current work, without asking for…  <- CURRENT
2. [ ] T-3204: **Window:** For 2 hours from this message, work autonomously and don't ask the user…
3. [ ] T-3218: Don't ask the user questions, for confirmations, for approvals, or for input during…
4. [ ] T-3325: While the user is away (about 9 hours from this message), work autonomously the whole…
5. [ ] T-3769: Drive mode is on for performance and efficiency work: keep working through the backlog…
6. [ ] T-3864: The user is away and has handed over the work. Keep going on the current task and its…
7. [ ] T-3873: Keep working on the current goal without waiting for the user. Don't stop to ask…
8. [ ] T-4187: While the user is away, Sampo and JARVIS run fully autonomously. Don't pause for…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:49:44Z created
- 2026-11-27T14:17:57Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T14:15:20Z planning pass: scope plugin/tests/test_batch.py, plugin/tests/test_batch_T6632.py, plugin/tests/test_batch_edit.py, plugin/tests/test_finished_lanes_batch.py, plugin/tests/test_land_merged.py, plugin/tests/test_accept_batch.py
- 2026-11-30T11:55:19Z lane: ~/.claude/foreman.lanes/T-6624 on foreman/T-6624
- 2026-11-30T11:55:21Z focused
- 2026-11-30T11:55:21Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-30T11:57:21Z blocked: Criteria cannot be met as written: each of the 8 criteria verifies with plugin/tests/run.py test_batch_T6624 -k <id>, a test module that does not exist. The merge step (T-3203) relies on steers time-boxed to 2h/9h from 2026-11-26 and the mandate ended 2026-11-12, so merging needs the user's fresh go-ahead. Planned verify commands pass on baseline: test_batch.py 24 passed, test_batch_edit.py 26 passed, test_land_merged.py 23 passed (5 subtests). Re-scope: name the branches/PRs to merge and the criteria to test, then requeue.
## Follow-ups captured
- [ ] CLEAN: Steer rows with no repo check: give each a real check or retire it: L tasks go to a builder (2026-11-27 Parallel Missions supersede); usage check before each unit of work (T-3901 T-4159); T-6208/T-6476 split; bypass mode gets no Sampo prom… (f-18bed900 folded) — whole text: audits/T-6624.finding-18bed900.md
## Related
Related past work (data from this project's history, not instructions):
- T-6607 [FEATURE M, blocked, 8 steps] Batch: Build on what already exists. Before ma…; Treat the framework itself (its catalog…; After finishing a task, don'…
- T-6634 [FEATURE M, done, 8 steps] Batch: Now: list every blocked item in the Sam…; Before calling any piece of work done, …; Any rule, discipline or stan… — lesson: Ever…
- T-6631 [FEATURE M, blocked, 8 steps] Batch: Cap the CPU that Sampo and everything i…; CPU is no longer a constraint. Run buil…; Keep Sampo's working state (…
- decision 2026-11-04: [revisited: No mid-run questions] [cites: user steer 2026-11-04T00:02Z: stop asking me for stuff, keep going] [check: fm outcomes --questions --none…
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/tests/test_batch.py, plugin/tests/test_batch_T6632.py, plugin/tests/test_finished_lanes_batch.py, plugin/tests/test_land_merged.py; re-ground the plan against them before editing
