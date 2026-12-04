---
id: T-6733
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: [T-5285, T-5286, T-5287, T-5288, T-5289, T-5290, T-5291, T-5292, T-5293, T-5294, T-5295, T-5296, T-5297, T-5298, T-5299, T-5300, T-5313, T-5314, T-5315, T-5316, T-5317, T-5318, T-5319, T-5320]
source: user
created: 2026-11-26T01:50:49Z
updated: 2026-11-26T01:50:49Z
asked: derived
batch: [T-4237, T-4332, T-4333, T-4334, T-4335]
---
# Batch: PROGRAMME 6 Ward and ops: safe without …; The mined guard batch; Inventories as tests; Always current; Operations
## Raw request
> T-4237: PROGRAMME 6 Ward and ops: safe without friction, private, always current
> T-4332: Milestone m1 of T-4237 (PROGRAMME 6 Ward and ops: safe without friction, private, always current): The mined guard batch. Outcome: the false refusals mined from the other projects are fixed at their source and landed (T-4138 and T-4143 once the user grants the self-change gate; T-4154, T-4155)
> T-4333: Milestone m2 of T-4237 (PROGRAMME 6 Ward and ops: safe without friction, private, always current): Inventories as tests. Outcome: a test finds every option that runs its value, every state write a test could make outside its sandbox and every private-string sink; a new one fails the build until the guard or the sweep covers it (T-4240, T-4198, T-4199, T-4203)
> T-4334: Milestone m3 of T-4237 (PROGRAMME 6 Ward and ops: safe without friction, private, always current): Always current. Outcome: new model versions are picked up and re-pinned after a downgrade, installs keep sampo on PATH, and the old name is gone from folders and files (T-3854, T-3881)
> T-4335: Milestone m4 of T-4237 (PROGRAMME 6 Ward and ops: safe without friction, private, always current): Operations. Outcome: the other boxes, their disks, keys and pauses are watched and repaired by Sampo itself, with every pause owned (T-4208, T-4209, T-4217, T-4218)
## Interpretation
Reading 1: do T-4237, T-4332, T-4333, T-4334, T-4335 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6733. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4237: guard suites and the replay corpus stay green with the new inventories — verify with `python3 plugin/tests/run.py test_guard test_guard_evasions`
- [ ] T-4332: guard suites and the replay corpus stay green with the new inventories — verify with `python3 plugin/tests/run.py test_guard test_guard_evasions`
- [ ] T-4332: a refused call the same session rewrote and passed is recorded as one false refusal in any project, uncapped and without its command text, and sampo risk shows the count per rule — verify with `python3 plugin/tests/run.py test_false_refusals`
- [ ] T-4332: sampo measure guard-false-refusals reads false refusals a day over a window across projects and exits 1 above --max — verify with `python3 plugin/tests/run.py test_measure_refusals`
- [ ] T-4333: a test finds every option that runs its value, every state write a test could make outside its sandbox and every private-string sink; a new one fails the build until the guard or the sweep covers it (T-4240, T-4198, T-4199, T-4203)
- [ ] T-4333: every outside request that carries text (an HTTP body or query, a gh or glab write, a tracker post) and every model prompt site is found by a test and is routed through redact_local or reviewed with a reason; a new one fails the build
- [ ] T-4333: every --out write of task or machine text and the close line a train or a close writes to CHANGELOG are in the private-sink inventory, routed through redact_local or reviewed, and the count of writes the walk cannot place does not grow
- [ ] T-4333: the state-write inventory carries no open gap: under the test sandbox setup.paths and modelup.codex_newest write into the test folder, and a reviewed entry whose reason is a GAP fails the build
- [ ] T-4334: new model versions are picked up and re-pinned after a downgrade, installs keep sampo on PATH, and the old name is gone from folders and files (T-3854, T-3881)
- [ ] T-4334: a downgraded session goes back to the pinned model (with no pin, the alias of the model it fell from), and models.newest is re-applied once a day without the user, each change a ledger event — verify with `python3 plugin/tests/run.py test_model_current`
- [ ] T-4334: no tracked file or folder outside history names foreman except a symlink to its Sampo twin or a listed old-URL copy; the design plugin, output style, theme and opencode plugin carry the Sampo name — verify with `python3 plugin/tests/run.py test_old_names`
- [ ] T-4334: a fresh install lands in ~/.claude/sampo and the docs, prompts and templates name that home — verify with `python3 plugin/tests/run.py test_home_text`
- [ ] T-4334: after the home moves, session start points the PATH and rules links at the new home and the CLAUDE.md block names it — verify with `python3 plugin/tests/run.py test_setup_home`
- [ ] T-4335: the other boxes, their disks, keys and pauses are watched and repaired by Sampo itself, with every pause owned (T-4208, T-4209, T-4217, T-4218)
- [ ] T-4335: each added box's reach, key, disk and pause are read over the user's own ssh into a record refreshed when older than ten minutes, shown by sampo conductor remote and a doctor boxes line, with a refused key, an unreachable box and a box with no Sampo named apart (test_boxes)
- [ ] T-4335: keys are watched: a secrets file others can read is named and tightened to owner-only by sampo doctor --fix, and an unset key_env, a backend answering 401 or 403 and a box refusing the ssh key are named without any value (test_keys)
- [ ] T-4335: every pause has an owner and a lift: sampo pause on --until TIME lifts itself then, an agent's pause without a time lifts after sixty minutes, the user's stays until they lift it, and sampo pause names owner and lift (test_pause_until)
- [ ] T-4335: a disk at fail is repaired by Sampo itself: here the Stop sweep starts tidy's closed-lane reclaim at most once an hour; a box at fail runs its own tidy or the repair command the user registered for it, checked by the stored-command guard first (test_disk_repair)
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-4237: the mined guard batch lands (T-4138, T-4143, T-4154, T-4155)  <- CURRENT
2. [ ] T-4237: inventories as tests: options that run, state writes in tests, private strings
3. [ ] T-4237: always current: models, installs, names (T-3854, T-3881)
4. [ ] T-4237: ops: other boxes, disks, keys, pauses
5. [ ] T-4332: write the full plan: sampo big plan T-4332, then sampo big check T-4332
6. [ ] T-4333: write the full plan: sampo big plan T-4333, then sampo big check T-4333
7. [ ] T-4334: write the full plan: sampo big plan T-4334, then sampo big check T-4334
8. [ ] T-4335: write the full plan: sampo big plan T-4335, then sampo big check T-4335
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:49Z created
## Follow-ups captured
