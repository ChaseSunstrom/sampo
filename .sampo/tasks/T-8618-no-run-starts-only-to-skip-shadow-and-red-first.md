---
id: T-8618
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T05:46:34Z
updated: 2026-12-03T15:04:44Z
asked: verbatim
inferred_deps: [T-8558]
inferred_why: T-8558: named in its request
builder_model: haiku
lane_branch: worktree-wf_315d858f-8c5-116
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 57
predict_attempts: 1
plan0_at: 2026-12-03T08:02:58Z
plan0_scope: []
---
# No run starts only to skip: shadow and red-first runs decide before they launch
## Raw request
> FIX: No run starts only to skip: shadow and red-first runs decide before they launch
>   shadow.py:72, shadow.py:74 and redfirst.py:731 start a run and then skip it.
>   Related: T-8555 T-8556 T-8558 (builder lifecycle, already filed).
> CONTEXT: The user asked on 2026-11-29: "Can all coand failures, agent failures, review failures, be entirely mined in detail and have batch task fixes so stuff like them stops happening, but not 1-1, just genuinely all issues." Mined: the ledger since 2026-11-22 (23,386 lens findings, 4,713 tripwire flags, every command, agent and review failure event), grouped by root cause. Each item below is one class: fix the class, not the instance, and fold the overlapping tasks it names into it.
> DONE-WHEN: a skipped shadow or red-first run starts no process :: python3 plugin/tests/run.py test_local_shadow
## Interpretation
Reading 1 (chosen): a skip must be decided in the caller before any process, worktree or duty record exists. In plugin/lib/sampo/shadow.py a keyed-server skip and a no-timeout/nice skip are only decided inside run(), which launch() reaches after it claimed a loopback duty record and forked a watcher, and run() itself makes the throwaway worktree, temp home and seed before it checks the key; in plugin/lib/sampo/redfirst.py spawn() Popens a job that then finds no criterion needing a test (candidates() todo empty) and only writes a record. Reading 2 (ruled out): remove the watcher's re-probe 'server changed since launch' skip (a real race, kept) or fold in the builder-lifecycle tasks T-8555/T-8556/T-8558 (different files, already filed).
## Assumptions (confidence)
## Acceptance criteria
- [ ] a keyed or coreutils-less skip starts no watcher, claims no duty record and makes no worktree or temp home — verify with `python3 plugin/tests/run.py test_local_shadow -k SkipStartsNothing`
- [ ] a plan whose criteria need no written test starts no red-first process (spawn does not Popen) and still stores its skipped reasons for the brief — verify with `python3 plugin/tests/run.py test_lanes -k RedFirstDecides`
- [ ] the related builder-lifecycle tasks T-8555, T-8556 and T-8558 stay separate (their lanepilot files untouched) and the whole shadow module stays green — verify with `python3 plugin/tests/run.py test_local_shadow`
## Non-goals
## Approach (options → choice → why)
Option 1: add the keyed-server and coreutils checks to skip_reason (new key arg) so launch() skips before _duty_claim and fork, move run()'s checks above throwaway(), and have redfirst.spawn() compute candidates() before Popen and settle the record in-process when nothing needs a test; likely outcome: no process or tree for any skip, small diff in 2 files. Option 2: use-what-exists: skip_reason() and candidates() already hold the decisions, so only call them earlier; likely outcome: same as option 1 with no new decision code. Option 3: do-less: only reorder checks inside run(); fails if launch() still forks a watcher and claims a duty record for a keyed server. Option 4: a post-hoc reaper for skipped runs; fails if the process and tree were already made, which is the cost to remove. Choice 2 (80%): reuse the existing decision functions, call them before any start.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, CHANGELOG.md; past FIXes T-10000, T-5906, T-6332, T-6548, T-6559.
## Execution prompt
## Steps
1. [ ] Write class SkipStartsNothing in plugin/tests/test_local_shadow.py: launch() with a picked keyed server (key_env set) and with shutil.which stubbed to None must not call os.fork or _duty_claim and must log local_build_skipped; run() with key must not call throwaway or mkdtemp (stubs raise AssertionError). Confirm red.
2. [ ] Write class RedFirstDecides in plugin/tests/test_lanes.py beside RedFirst: spawn() for a brief whose criteria all select no test class or whose class already exists at base must not call subprocess.Popen, and load(p, tid) then holds status ready with tests [] and the skipped reasons. Confirm red.
3. [ ] shadow.py: extend skip_reason(tier, verify, server, key=None) with the keyed-server and no timeout/nice reasons; pass picked['key_env'] from launch() so it skips before _duty_claim and os.fork; in run() move the key and coreutils checks above throwaway() (keep the checks as a guard).  <- CURRENT
4. [ ] redfirst.py spawn(): before Popen, under the lock it already holds, call candidates(); when todo is empty store the settled record through _store with the mark and return None without a process; otherwise Popen as today. Keep the debounce and seq rules.
5. [ ] Run both new classes, then python3 plugin/tests/run.py test_local_shadow and the RedFirst classes in test_lanes (-k RedFirst), then sampo check --affected.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_local_shadow -k SkipStartsNothing` → ✗ exit 1 · run.py: no test matches test_local_shadow with -k SkipStartsNothing [ran] [world c30dcdb9a4] (2026-12-03T06:05:17Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k RedFirstDecides` → ✗ exit 1 · run.py: no test matches test_lanes with -k RedFirstDecides [ran] [world c30dcdb9a4] (2026-12-03T06:05:17Z)
- (ac 1) `python3 plugin/tests/run.py test_local_shadow -k SkipStartsNothing` → ✗ exit 124 · run.py: rerun with --deadline 200 to let the classes it stopped finish (T-4262) / run.py: stopped at its deadline [ran] [tree 9ccc46464689] [world c30dcdb9a4] (2026-12-03T08:15:36Z)
- (ac 1) `python3 plugin/tests/run.py test_local_shadow -k SkipStartsNothing` → ✗ exit 1 · run.py: no test matches test_local_shadow with -k SkipStartsNothing [ran] [world c30dcdb9a4] (2026-12-03T15:04:44Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k RedFirstDecides` → ✗ exit 1 · run.py: no test matches test_lanes with -k RedFirstDecides [ran] [world c30dcdb9a4] (2026-12-03T15:04:44Z)
## Log
- 2026-11-30T05:46:34Z created
- 2026-12-03T06:05:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8618.builder.md
- 2026-12-03T08:02:58Z focused
- 2026-12-03T08:02:58Z predicted from its closes: 57 min, 1 attempt(s)
- 2026-12-03T08:04:24Z focused
- 2026-12-03T15:03:52Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_315d858f-8c5-116 (branch worktree-wf_315d858f-8c5-116 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8606 [FIX M, planned, 3 steps] Report tripwire checks the ledger before flagging, and builder reports carry one check…
- T-8670 [FIX L, planned, 4 steps] Batch: review and close judged by tree, paid only when it can change the outcome
- T-8608 [FIX M, planned, 4 steps] Reviewers bind to the brief path in their prompt, so verdicts land on the right task and…
- decision 2026-12-01: Loopback duty state lives in shadow-duty.json under the state folder; the parent opens the record before the fork, the watcher closes it
