---
id: T-9679
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/recover.py, plugin/lib/sampo/lanes.py, plugin/tests/test_recover.py]
depends_on: []
source: discovered
created: 2026-12-01T20:58:33Z
updated: 2026-12-01T21:02:33Z
asked: derived
builder: 2026-12-01T21:02:33Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Done-not-landed, repair it: a sweep finds every done task whose kept foreman/T-N branch is not on the trunk, classifies it (no-op, adds, conflict) and re-attaches the adds and conflict ones for the land and a resolver (part of T-9670)
## Raw request
> Done-not-landed, repair it: a sweep finds every done task whose kept foreman/T-N branch is not on the trunk, classifies it (no-op, adds, conflict) and re-attaches the adds and conflict ones for the land and a resolver (part of T-9670)
## Interpretation
Reading 1 (taken): 80 done tasks have kept foreman/T-N branches not on the trunk (45 add content, 33 conflict, 1 no-op, measured 2026-12-01 with git merge-tree); one sweep should find them all, classify them and put the ones with content back through the land, conflicts through a resolver. Reading 2 (ruled out): re-open each task and rebuild it from scratch; ruled out because the branches hold reviewed, tested work and a rebuild costs a builder per task.
## Assumptions (confidence)
## Acceptance criteria
- [ ] The sweep classifies kept branches of done tasks as no-op, adds or conflict, one line per task — verify with `python3 plugin/tests/run.py test_recover -k DoneUnlandedSweep`
- [ ] An adds branch is re-attached as its lane and queued for the land; a no-op branch is deleted with a line saying so — verify with `python3 plugin/tests/run.py test_recover -k DoneUnlandedSweep`
## Non-goals
## Approach (options → choice → why)
1. A sweep in lane recover: for each done task whose foreman/T-N branch is not an ancestor of the trunk, merge-tree --write-tree decides no-op (delete the branch, say so), adds (git worktree add from the branch, mark built for the land) or conflict (re-attach and print a resolver brief); likely outcome: one run puts 45 lanes into the next land. 2. Use what exists: lane recover already re-attaches a kept branch for one task; loop it over the done-unlanded list; fails if: recover refuses done tasks, so the sweep must reopen them to built first. 3. One train merges all the branches in order and bisects the reds; fails if: the 33 conflicts stop the train, so they need resolvers first anyway. 4. Do less: a report listing the branches for the lead; fails if: the lead hand-lands 78 branches. Choice 1 (70%) built on 2's recover path.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Failing tests on a fixture repo: three done tasks with kept branches (no-op, adds, conflict)  <- CURRENT
2. [ ] The sweep in lane recover: list done tasks, git merge-base --is-ancestor then merge-tree --write-tree, re-attach with git worktree add, mark built; conflicts get a resolver brief
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_recover -k DoneUnlandedSweep` → ✗ exit 1 · run.py: no test matches test_recover with -k DoneUnlandedSweep [ran] [world c30dcdb9a4] (2026-12-01T21:02:17Z)
- (ac 2) `python3 plugin/tests/run.py test_recover -k DoneUnlandedSweep` → ✗ exit 1 · run.py: no test matches test_recover with -k DoneUnlandedSweep [ran] [world c30dcdb9a4] (2026-12-01T21:02:17Z)
## Log
- 2026-12-01T20:58:33Z created
- 2026-12-01T21:02:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9679.builder.md
## Follow-ups captured
