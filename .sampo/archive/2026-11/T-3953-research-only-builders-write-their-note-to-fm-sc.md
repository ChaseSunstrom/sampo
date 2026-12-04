---
id: T-3953
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-11-08T17:11:19Z
updated: 2026-11-09T16:25:50Z
inferred_deps: [T-3933]
inferred_why: T-3933: named in its request
base: 5db3025c361a0416a142edeb0f1cb5ceca33c92c
base_tree: 158353ff858e6f0b08279a83b2717a75c1b9f448
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-09T15:07:03Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
verified: strong
lane_stop: merged 2026-11-09T16:19:13Z
lane_verified: cc518d79f57f208bb15d4626a841fe7817d61dc6
---
# Research lane brief tells the builder to file its note with research add
## Raw request
> Research-only builders write their note to .fm-scratch (git-ignored), so the Agent tool's auto-cleanup removes the worktree as unchanged and the note is lost (T-3933's note was rebuilt from the transcript): lane brief for RESEARCH tasks must have the builder file it with sampo research add (state, not the tree) before reporting
## Interpretation
S: builder_brief tells a RESEARCH builder nothing about where its note goes; a note in git-ignored .fm-scratch is lost when the worktree is auto-cleaned as unchanged. Add a section to the brief of a RESEARCH task: file the note with sampo research add NAME --from-agent FILE (state, not the tree) before reporting.
## Assumptions (confidence)
## Acceptance criteria
- [x] the lane brief of a RESEARCH task carries the research-add instruction naming the task id; a FIX task's brief does not — verify with `python3 plugin/tests/run.py test_lanes`
## Non-goals
No change to the Agent tool cleanup, to .fm-scratch, or to how non-research lanes report.
## Approach (options → choice → why)
1) do less: one sentence in the delegate skill doc. fails if: builders read only their brief. 2) use what exists: the CLEAN Behaviour lock pattern in builder_brief (type-specific section) plus the existing sampo research add. fails if: --from-agent needs a file the builder cannot write outside the tree. 3) full: the close also refuses a RESEARCH lane with no note in state. fails if: some research tasks legitimately need no note. Choice 2 (85%): the brief is the only thing the builder reads.
## Risks and rollback
## Execution prompt
Files: plugin/lib/sampo/lanes.py builder_brief (type-specific blocks near line 2056), plugin/tests/test_lanes.py. Test first: lane brief of a RESEARCH task must contain 'sampo research add' and its id, a FIX brief must not. Copy the CLEAN Behaviour lock block shape. Check cmd_research (cli.py ~4953) flags: name, --from-agent, --file.
## Steps
1. [x] Red first in plugin/tests/test_lanes.py: copy the lane brief --json test near line 541 (task new ... --json, then sampo lane brief ID --json and read the file at path); one task with --type RESEARCH asserts the heading and 'sampo research add' and its id, one FIX asserts absence
2. [x] plugin/lib/sampo/lanes.py builder_brief (~line 2056): next to the CLEAN Behaviour lock block add if b.type == 'RESEARCH': parts += a section 'Filing your note' saying: write the note to a file outside the tree, run sampo research add ID-note --from-agent FILE before you report, never leave it only in .fm-scratch or the worktree
## Resume here
## Docs impact
none: the brief itself carries the instruction
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k research_brief_tells` → ✗ exit 1 · Ran 1 tests in 74.9s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 0.9 s) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree b2e6d1cff7f0] [world 3c28630d6b] (2026-11-09T15:08:39Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k research_brief_tells` → exit 0 · Ran 1 tests in 16.8s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 0.8 s) / OK [ran] [tree 30ebd64cf7b5] [world 3c28630d6b] (2026-11-09T15:12:00Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k research_brief_tells` → exit 0 · Ran 1 tests in 48.9s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 0.9 s) / OK [ran] [tree 30ebd64cf7b5] [world 3c28630d6b] (2026-11-09T15:12:49Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 73 tests in 64.0s (73 jobs, 16 at a time; slowest: Land 5s, Lanes.test_finish_after_two_other_merges_has_no_audit_gap 2s, Lanes.test_another_lanes_merge_of_a_proved_file_asks_no_proof 2s; cpu 46.2 [ran] [tree 30ebd64cf7b5] [world 3c28630d6b] (2026-11-09T15:13:54Z)
- `python3 plugin/tests/run.py test_lanes -k research_brief_tells` → ✗ exit 1 · Ran 1 tests in 18.3s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 3.4 s) / FAILED (1 classes: test_lanes.Lanes) (start tree + this task's tests) [ran] [tree 30ebd64cf7b5] [world 3c28630d6b] (2026-11-09T15:14:22Z)
- `python3 plugin/tests/run.py test_lanes -k research_brief_tells` → exit 0 · Ran 1 tests in 7.5s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 0.9 s) / OK [ran] [tree 30ebd64cf7b5] [world 3c28630d6b] (2026-11-09T15:14:22Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T15:13:54Z [ran] [tree 30ebd64cf7b5] [world 3c28630d6b] (2026-11-09T15:14:26Z)
- (audit edge) `self: read the diff: builder_brief adds a 'Filing your note' section only for b.type RESEARCH, naming 'sampo research add <ID>-note --file <file>' (research add takes a name and --file, checked against its help); other types get no new text; test_lanes is green` → a RESEARCH task that also changes code still gets the section (harmless: the note is extra); the section sits beside the CLEAN behaviour lock and before the warnings, so brief order is unchanged for other types [tree 30ebd64cf7b5] (2026-11-09T15:14:26Z)
- (audit self) `self: read the diff: builder_brief adds a 'Filing your note' section only for b.type RESEARCH, naming 'sampo research add <ID>-note --file <file>' (research add takes a name and --file, checked against its help); other types get no new text; test_lanes is green` → no findings [tree 30ebd64cf7b5] (2026-11-09T15:14:26Z)
## Log
- 2026-11-08T17:11:19Z created
- 2026-11-08T18:26:06Z planned from capture
- 2026-11-09T15:06:52Z set status=planned, scope=['plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py']
- 2026-11-09T15:06:53Z lane: ~/.claude/foreman.lanes/T-3953 on foreman/T-3953
- 2026-11-09T15:07:03Z focused
- 2026-11-09T15:07:03Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-09T15:23:23Z done
- 2026-11-09T15:23:31Z committed 20b218ce4 (1 file)
- 2026-11-09T16:19:13Z merged foreman/T-3953 in merge train
- 2026-11-09T16:19:16Z lane removed: ~/.claude/foreman.lanes/T-3953
- 2026-11-09T16:25:50Z verified: the full suite is green on d94739fbc, which contains cc518d79f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2904 [CLEAN M, dropped, 1 steps] Keep 12's port scripts (port.py, annotate.py) in the repo under site/tools, writing…
- T-3406 [FIX M, done, 1 steps] Sampo lane train can never pass in this repo: its gates run in a scratch worktree, where… — lesson: none: a reviewed builder lane; its less…
- T-3704 [FIX M, active, 1 steps] Agents never need rm for Sampo's own bookkeeping, and doctor names the prompts Claude Code itself will raise: a hook allow can't override…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_lane_overlap.py, plugin/tests/test_lane_twins.py, plugin/tests/test_lanes.py, plugin/tests/test_macros.py, plugin/tests/test_verify_unitte…
## Preflight
Changed in scope since this was planned (2026-11-08): plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: a RESEARCH task's lane brief tells its builder to file the note with sampo research add before reporting, so the note lives in Sampo's state and survives the worktree's cleanup (T-3953)
TITLE: research lane briefs say where the note goes (T-3953)
LESSON: work that leaves no tracked change must be filed in state, or the tooling that cleans unchanged worktrees deletes it
NUMBERS: one research note (T-3933) rebuilt from a transcript
DOCS: none: the brief itself carries the instruction
## Measurements
one research note (T-3933) rebuilt from a transcript
## Why not caught
no test built a brief for a RESEARCH task; the brief was written for code tasks whose work is the branch itself
## Lessons
- work that leaves no tracked change must be filed in state, or the tooling that cleans unchanged worktrees deletes it
## Plan gaps
- failed first: step 1 Red first in plugin/tests/test_lanes.py: copy the lane brief --json test near line 541 (task new ..…
## Files touched
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lanes.py
