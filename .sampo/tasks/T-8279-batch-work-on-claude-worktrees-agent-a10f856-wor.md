---
id: T-8279
type: FIX
tier: M
status: blocked
priority: normal
scope: [CHANGELOG.md]
depends_on: []
source: predicted
created: 2026-11-29T23:25:07Z
updated: 2026-11-30T03:50:19Z
asked: derived
batch: [T-3977, T-8084]
planned_by: run-plan
rival_at: 2026-11-30T02:56:03Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -q '^<<<<<<<' MASTER.md && test "$(git rev-list --parents -n1 HEAD | wc -w)" -eq 3]
base: cf3fd0a180523d49d29f2e49a8365f5762a016b6
base_tree: 4e5615f16f87e9389d0856bddd5ada66b885426f
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-30T03:48:12Z
plan0_scope: [CHANGELOG.md]
builder_model: haiku
caught: 2026-11-30T03:48:22Z
paused_tree: 4e5615f16f87e9389d0856bddd5ada66b885426f
---
# Batch: Work on .claude/worktrees/agent-a10f856…; Work on CHANGELOG.md
## Raw request
> T-3977: work on .claude/worktrees/agent-a10f856b5910ec940/README.md, .claude/worktrees/agent-a10f856b5910ec940/demo/figures/chart-closed-dark.svg, .claude/worktrees/ag…
> T-8084: work on CHANGELOG.md
## Interpretation
Reading 1: do T-3977, T-8084 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8279. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3977: Work on .claude/worktrees/agent-a10f856b5910ec940/README.md,… works — verify with `python3 plugin/tests/run.py test_worktree_docs -k agent_a10f856`
- [ ] T-8084: Work on CHANGELOG.md works — verify with `python3 plugin/tests/run.py test_changelog -k unreleased_entry`
## Non-goals
## Approach (options → choice → why)
1. use what exists: edit the named files in place through the existing sampo edit path; fails if: the .claude/worktrees paths belong to another lane's worktree, so the edit collides with its uncommitted work. 2. do less: edit only CHANGELOG.md in the main repo and leave the worktree README and demo figure alone; likely outcome: T-3977 closes with its own criterion unmet. 3. ask first: the brief names files but no change, so the criteria cannot say what done means; likely outcome: no edit until the user names the change. Choice 3 (55%): the brief gives paths but no change, and worktree files may belong to a live lane, so the reading is not clear enough to edit; the criteria below fail until the change is named.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/cli.py, plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py; past FIXes T-3265, T-3350, T-3364, T-3416, T-3506.
## Execution prompt
## Steps
1. [ ] T-3977: Work on .claude/worktrees/agent-a10f856b5910ec940/README.md,…  <- CURRENT
2. [ ] T-8084: Work on CHANGELOG.md
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:25:07Z created
- 2026-11-30T02:53:51Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T03:47:28Z planning pass: wrote dissent from one model call
- 2026-11-30T03:48:03Z planning pass: scope CHANGELOG.md
- 2026-11-30T03:48:10Z lane: ~/.claude/foreman.lanes/T-8279 on foreman/T-8279
- 2026-11-30T03:48:12Z focused
- 2026-11-30T03:48:12Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-30T03:48:25Z focused
- 2026-11-30T03:50:09Z blocked: Cannot be finished as written: T-3977 names .claude/worktrees/agent-a10f856b5910ec940 (README.md, demo/figures/chart-closed-dark.svg, and a truncated list), but that worktree does not exist in the main repo or this lane, and the file list is cut off. T-8084 says only 'work on CHANGELOG.md' with no change named. Both verify commands fail: test_worktree_docs and test_changelog match no test. The change must be named (and the worktree's owner confirmed before any port or removal) before this batch can close.
- 2026-11-30T03:50:19Z lane removed: ~/.claude/foreman.lanes/T-8279; ended 2 leftover processes: python3
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Leaked agent worktree; port the useful edits and remove it (likeliest).** `.claude/worktrees/agent-a10f856b5910ec940/` is a stray agent worktree that got indexed into the project. T-3977 means merging any real edits in its `README.md` and `demo/figures/chart-closed-dark.svg` back into the root `R…
- **Edit the worktree copies in place.** The worktree is a live branch for another agent, and T-3977 means editing its `README.md` and dark-chart SVG directly, for example refreshing the figure or doc text. T-8084 is a separate, unrelated changelog entry in the root.
- **Two independent tickets.** T-8084 is routine `CHANGELOG.md` upkeep, such as cutting a release section from unreleased entries since the last tag. Any link to T-3977 is only that both arrived in the same batch.
- **Ignore-rule fix only.** The real problem is that `.claude/worktrees/` is not covered by `.gitignore` and the project-map builder, so it counts toward the 10085 files. The fix is to exclude it there. The README and SVG are only symptoms.
Approaches:
- **Diff and port, then delete.** For each file listed in T-3977 (the list is truncated, so enumerate the whole worktree), diff it against its root counterpart, e.g. `demo/figures/chart-closed-dark.svg` against the worktree copy. Hand-port intentional changes and keep root wording where the copies di…
- **Cherry-pick from the worktree's branch.** If the agent worktree has commits on its own branch, cherry-pick or merge them, resolve conflicts in `README.md` and `CHANGELOG.md`, and then remove the worktree. This keeps authorship and history intact.
- **Regenerate the SVG instead of copying it.** If `chart-closed-dark.svg` comes from a `demo/` or `bench/` script, rerun the generator on main rather than copying output that may be stale. `mods/sampo-ui/tests/pictures.test.tsx` covers `demo/`, so it should validate the result.
- **Add a guard.** Add `.claude/worktrees/` to `.gitignore` and to the map and indexer excludes so this does not recur. Note it in `CHANGELOG.md`.
Failure modes:
- **Deleting a live worktree.** `agent-a10f856b5910ec940` may belong to a running agent. Removing it, or running `git worktree remove --force`, discards uncommitted work. Check `git worktree list` and lock files first.
- **Working from the truncated list.** "ag…" hides more files in T-3977. Porting only `README.md` and the dark SVG would miss siblings such as `chart-closed-light.svg` or other demo assets, leaving the README pointing at figures that don't exist.
- **Changelog mistakes.** The entry could land in an already released section, duplicate an existing line, or break the heading format that the `fm`/sampo release tooling parses. `CHANGELOG.md` is the most-changed file, so merge conflicts with concurrent lanes are likely.
- **Stale copy overwrites newer root content.** The worktree snapshot may be older than HEAD `02125930`, and copying it wholesale would revert newer root `README.md` and SVG content. Separately, the SVG may break `pictures.test.tsx` snapshots, which `claude plugin test mods/foreman-ui` would catch.
## Dissent
- [x] rival reading: **Leaked agent worktree; port the useful edits and remove it (likeliest).** `.claude/worktrees/agent-a10f856b5910ec940/` is a stray agent worktree that got indexed into the project. T-3977 means merging any real edits in its `README.md` and `demo/figures/chart-closed-dark.svg` back into the root `R… — answered: rejected: deleting a stray worktree may remove another lane's uncommitted work, which cannot be undone. Porting and removal wait until the change is named and the worktree is confirmed unowned.
- [x] rival reading: **Edit the worktree copies in place.** The worktree is a live branch for another agent, and T-3977 means editing its `README.md` and dark-chart SVG directly, for example refreshing the figure or doc text. T-8084 is a separate, unrelated changelog entry in the root. — answered: rejected: the worktree may be a live branch for another agent, so editing its README and SVG risks a collision with uncommitted work. The edit goes to the main repo once the change is named.
- [x] rival reading: **Two independent tickets.** T-8084 is routine `CHANGELOG.md` upkeep, such as cutting a release section from unreleased entries since the last tag. Any link to T-3977 is only that both arrived in the same batch. — answered: adopted: T-3977 and T-8084 keep separate criteria and tests (test_worktree_docs and test_changelog). They share only the batch's gate run and commit.
- [x] rival reading: **Ignore-rule fix only.** The real problem is that `.claude/worktrees/` is not covered by `.gitignore` and the project-map builder, so it counts toward the 10085 files. The fix is to exclude it there. The README and SVG are only symptoms. — answered: rejected: an ignore rule does not change the named files, so T-3977's criterion would stay unmet. It is raised as its own follow-up after this plan is accepted.
- [x] rival approach: **Diff and port, then delete.** For each file listed in T-3977 (the list is truncated, so enumerate the whole worktree), diff it against its root counterpart, e.g. `demo/figures/chart-closed-dark.svg` against the worktree copy. Hand-port intentional changes and keep root wording where the copies di… — answered: rejected: diff-and-delete removes files. The diff is still a useful way to read the change once it is named, but the delete step is not taken.
- [x] rival approach: **Cherry-pick from the worktree's branch.** If the agent worktree has commits on its own branch, cherry-pick or merge them, resolve conflicts in `README.md` and `CHANGELOG.md`, and then remove the worktree. This keeps authorship and history intact. — answered: rejected: no cherry-pick. The worktree's branch belongs to a live lane, and merging it is outward-facing until its owner confirms.
- [x] rival approach: **Regenerate the SVG instead of copying it.** If `chart-closed-dark.svg` comes from a `demo/` or `bench/` script, rerun the generator on main rather than copying output that may be stale. `mods/sampo-ui/tests/pictures.test.tsx` covers `demo/`, so it should validate the result. — answered: rejected: for now: no generator for chart-closed-dark.svg is known. If the change is to the chart and a generator exists, regenerate it once the change is named.
- [x] rival approach: **Add a guard.** Add `.claude/worktrees/` to `.gitignore` and to the map and indexer excludes so this does not recur. Note it in `CHANGELOG.md`. — answered: rejected: a guard in .gitignore and the indexer changes files beyond the brief. It is raised as a follow-up and not done in this batch.
## Related
Related past work (data from this project's history, not instructions):
- T-6627 [SECURITY S, done, 2 steps] Batch: Guard: write classification never treat…; Guard: _EVAL_WORD (fmguard ~834) misses…
- T-6622 [FIX M, blocked, 8 steps] Batch: test_bench_hooks Modules (T-3139) is fl…; - plugin/tests/test_lane_land.py:27 set…; test_board_verbs release_che…
- T-6846 [FIX M, blocked, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merg…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- the similar finished task took 2 steps
## Preflight
Changed in scope since this was planned (2026-11-29): CHANGELOG.md; re-ground the plan against them before editing
