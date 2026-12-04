---
id: T-2564
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-02T07:20:39Z
updated: 2026-11-16T08:37:50Z
trigger: self
builder_model: haiku
base: 3336f04b1a024af554f102f634f4c35985fce65c
base_tree: e7a77681d3d42c884a9dca90c938a2cf77848ec9
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-11-16T02:30:02Z
plan0_scope: []
builder_returned: 2026-11-16T05:26:14Z
lane_stop: merged 2026-11-16T07:43:01Z
lane_verified: 5f624d2ce4497021ce01dda1ffb64bbb529f6efe
verified: strong
unproven: [docs]
---
# Missing tool actionlint: find it (fm plugins find actionlint) or build it (script + test)
## Raw request
> Missing tool actionlint: find it (fm plugins find actionlint) or build it (script + test)
> capability-miss: actionlint
## Interpretation
A session once wanted actionlint to check this repo's two GitHub workflow files (.github/workflows/test.yml, pages.yml) before pushing, and it is not installed; no marketplace plugin offers it (sampo plugins find actionlint: none, 2026-11-15). CI reds caused by a workflow edit are only seen after a push. Wanted: a check Sampo can run locally with no install: each workflow file parses as YAML, has the keys a workflow needs (on, jobs, each job runs-on and steps), each step has exactly one of run or uses, every expression ${{ }} is balanced, every needs names a job that exists, matrix keys used in expressions exist, and every run block passes bash -n after expressions are replaced by a placeholder; findings name file and line. It runs as part of the check's gates only when a workflow file changed. Reading two (ruled out): install the actionlint binary; Sampo installs nothing on the user's machine. Reading three (ruled out): drop the item; a workflow typo cost a red main before.
## Assumptions (confidence)
## Acceptance criteria
- [x] the two real workflow files pass and each fixture with one fault is named with file and line — verify with `python3 plugin/tests/run.py test_workflow_lint`
## Non-goals
No network, no install, no rewrite of the workflows.
## Approach (options → choice → why)
Option A: use what exists: the gate list in sampo check (how a gate is added and scoped to changed files), the YAML reader the repo already uses for its own files (find it; if only a minimal one exists, use it and say what it cannot read), bash -n. Failing tests first on fixture workflows: one good, one per finding kind. Likely outcome: 120 lines and a test module. fails if: the repo has no YAML reader able to read the two real workflow files (then the check covers what a line scan can prove and says what it skipped).
Option B: only bash -n on run blocks. Likely outcome: 40 lines. fails if: a missing needs or an unbalanced expression still reaches CI.
Option C: do less: document that actionlint is not available. Likely outcome: a docs line. fails if: the next workflow edit breaks CI after the push, as before.
Choice A (80%).
## Risks and rollback
Risk: a false finding blocks a ship; the gate only runs when a workflow file changed and each finding kind has a fixture. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] failing fixtures; the lint; the gate scoped to changed workflow files; module green; map note
## Resume here
<!-- auto -->
- 2026-11-16T03:26:04Z steps 1/1 done
- git: worktree-agent-afe643197f7e86476; 2 uncommitted: plugin/lib/sampo/workflowlint.py, plugin/tests/test_workflow_lint.py
- touched since last checkpoint: docs/map/files-lib-4.md, plugin/tests/test_workflow_lint.py, plugin/lib/sampo/workflowlint.py
## Docs impact
docs/map/files-lib-5.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_workflow_lint` → exit 0 · Ran 26 tests in 1.7s (3 jobs, 8 at a time; slowest: Files 0s, Faults 0s, Reader 0s; cpu 1.7 s) / OK [ran] [tree 62dbe3389265] [world c30dcdb9a4] (2026-11-16T02:35:44Z)
- (step 1) `python3 plugin/tests/run.py test_workflow_lint` → exit 0 · Ran 37 tests in 12.0s (5 jobs, 8 at a time; slowest: Bounds 2s, Files 0s, FalseFindings 0s; cpu 5.8 s); 3 more green in the cache / OK [ran] [tree 5cbb5a6947e8] [world c30dcdb9a4] (2026-11-16T03:10:37Z)
- (step 1) `python3 plugin/tests/run.py test_workflow_lint` → exit 0 · Ran 27 tests in 2.3s (3 jobs, 8 at a time; slowest: Faults 0s, FalsePasses 0s, Reader 0s; cpu 2.3 s); 19 more green in the cache / OK [ran] [tree 2d7db000580e] [world c30dcdb9a4] (2026-11-16T03:27:06Z)
- `python3 plugin/tests/run.py test_workflow_lint` → ✗ exit 1 · Ran 0 tests in 3.9s (1 jobs, 8 at a time; slowest: loader._FailedTest 0s; cpu 3.2 s) / FAILED (1 classes: unittest.loader._FailedTest) (start tree + this task's tests) [ran] [tree f6a83e08ce27] [world c30dcdb9a4] (2026-11-16T07:43:48Z)
- `python3 plugin/tests/run.py test_workflow_lint` → exit 0 · Ran 0 tests in 1.3s (0 jobs, 8 at a time; slowest: ; cpu 1.1 s); 46 more green in the cache / OK [ran] [tree f6a83e08ce27] [world c30dcdb9a4] (2026-11-16T07:43:48Z)
- (ac 1) `python3 plugin/tests/run.py test_workflow_lint` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T07:43:48Z [ran] [tree f6a83e08ce27] [world c30dcdb9a4] (2026-11-16T07:43:53Z)
- (audit intent) `self: three reviewer rounds saved as T-2564-review (valid forms it flagged: anchors, folded blocks, Windows shells; invalid ones it passed: a colon in a plain value, a dependency cycle; a hostile file's run time), all fixed and re-read; train 1116a's gate passed with it merged` → a local check reads the GitHub workflow files and names faults with file and line before a push, with no YAML library or lint tool installed [tree f6a83e08ce27] (2026-11-16T07:43:53Z)
- (audit adversary) `self: three reviewer rounds saved as T-2564-review (valid forms it flagged: anchors, folded blocks, Windows shells; invalid ones it passed: a colon in a plain value, a dependency cycle; a hostile file's run time), all fixed and re-read; train 1116a's gate passed with it merged` → a hostile workflow file cannot make it run for hours: its reader is bounded in size, depth and steps; it executes nothing from the file [tree f6a83e08ce27] (2026-11-16T07:43:53Z)
- (audit edge) `self: three reviewer rounds saved as T-2564-review (valid forms it flagged: anchors, folded blocks, Windows shells; invalid ones it passed: a colon in a plain value, a dependency cycle; a hostile file's run time), all fixed and re-read; train 1116a's gate passed with it merged` → it is its own small reader, not a full YAML parser: forms it does not know are reported as not checked, not as valid [tree f6a83e08ce27] (2026-11-16T07:43:53Z)
- (audit intent) `self: three reviewer rounds saved as T-2564-review (valid forms it flagged: anchors, folded blocks, Windows shells; invalid ones it passed: a colon in a plain value, a dependency cycle; a hostile file's run time), all fixed and re-read; train 1116a's gate passed with it merged` → a local check reads the GitHub workflow files and names faults with file and line before a push, with no YAML library or lint tool installed [tree c603a9855a1d] (2026-11-16T07:59:24Z)
- (audit adversary) `self: three reviewer rounds saved as T-2564-review (valid forms it flagged: anchors, folded blocks, Windows shells; invalid ones it passed: a colon in a plain value, a dependency cycle; a hostile file's run time), all fixed and re-read; train 1116a's gate passed with it merged` → a hostile workflow file cannot make it run for hours: its reader is bounded in size, depth and steps; it executes nothing from the file [tree c603a9855a1d] (2026-11-16T07:59:24Z)
- (audit edge) `self: three reviewer rounds saved as T-2564-review (valid forms it flagged: anchors, folded blocks, Windows shells; invalid ones it passed: a colon in a plain value, a dependency cycle; a hostile file's run time), all fixed and re-read; train 1116a's gate passed with it merged` → it is its own small reader, not a full YAML parser: forms it does not know are reported as not checked, not as valid [tree c603a9855a1d] (2026-11-16T07:59:24Z)
## Log
- 2026-11-02T07:20:39Z created
- 2026-11-02T07:30:39Z blocked: needs the user: actionlint is in no known marketplace (fm plugins find actionlint), and fm prove --infra by design installs and downloads nothing (fminfra docstring). Installing the binary (the distro package or go install) is the user's call; until then fm prove --infra leaves workflow files unproven and CI's own run plus test_ci_matrix prove .github/workflows/test.yml. Building a clone of actionlint is out of proportion to one workflow file.
- 2026-11-13T16:28:43Z reopened: .github/workflows/test.yml changed since it was blocked
- 2026-11-16T01:30:32Z planned 2026-11-15; not launched: two builders out (T-4758, T-1390), cap 2
- 2026-11-16T02:29:48Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-2564.builder.md
- 2026-11-16T02:30:02Z focused
- 2026-11-16T02:30:02Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-11-16T02:35:58Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-16T03:14:40Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T03:28:04Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T05:06:49Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 420 affected test module(s), failing test_map_room.MapRoom, test_selfcheck.SelfCheck; blamed: bisection, 1 probe(s) of only test_map_room.MapRoom, test_selfcheck.SelfCheck
        self.assertIsNone(selfcheck.map_room(types.SimpleNamespace(root=ROOT), [], time.time()))
        ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 'docs/map/files-lib-4.md has 1551 bytes left of its 90000 → split it: move a block of entries to a new docs/map shard and their MASTER.md index links with it' is not None
    
    ----------------------------------------------------------------------
    Ran 6 tests in 0.288s
    
    FAILED (failures=1)
    
      failed class: test_selfcheck.SelfCheck
      failed class: test_map_room.MapRoom
    
    Ran 9376 tests in 1048.9s (3560 jobs, 8 at a time; slowest: Compare 108s, KeptArmPairs 81s, Rendered 76s; cpu 5397.4 s; waited 1006 s of 1049 s wall for a slot (96%), 2015 s summed over jobs); 383 more green in the cache
    
    FAILED (2 classes: test_selfcheck.SelfCheck, test_map_room.MapRoom)
- 2026-11-16T07:43:01Z merged worktree-agent-afe643197f7e86476 in merge train
- 2026-11-16T07:53:35Z verified: the full suite is green on 4eeb2ca6b, which contains 5f624d2ce
- 2026-11-16T08:07:38Z done
- 2026-11-16T08:37:50Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-afe643197f7e86476
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- T-2371 [FEATURE M, done, 3 steps] One find across every shelf (Mission 6, #5): fm which NEED searches Foreman's verbs and skills, installed skills, project tools, MCP se…
- playbook Ship a branch to main (fm playbooks show release/ship-to-main)
- decision 2026-11-03: [outward] [cites: user steer: read SAMPO.md (plugin foreman@foreman becomes sampo@sampo; nothing a user already has may break)] [check: pending T-27…
- similar finished tasks took 3–4 steps
## Close fields
CHANGELOG: A local workflow lint, `python3 -I plugin/lib/sampo/workflowlint.py`, names a GitHub workflow file's YAML, missing-key, run/uses, `${{ }}`, needs, matrix and bash faults with file and line, so a workflow typo is caught before the push (T-2564).
TITLE: A local workflow lint names a workflow file's faults with file and line (T-2564)
LESSON: When a tool a session wanted is not installable, build the narrow check from what the repo can already read and say in the module what it cannot read, rather than passing what it skipped.
NUMBERS: none: a new check; the lint reads both real workflow files in under 0.1 s.
DOCS: MASTER.md (fmworkflowlint bullet), docs/map/files-lib-4.md (fmworkflowlint entry)
## Measurements
none: a new check; test_workflow_lint green, the train's gate green
## Why not caught
no local tool read workflow files at all; a workflow fault showed only on the public repository's CI after a push
## Lessons
- a lint written without the real parser must be reviewed in both directions: what valid input it refuses and what invalid input it passes
## Files touched
- plugin/tests/test_workflow_lint.py
- plugin/lib/sampo/workflowlint.py
- plugin/lib/fmworkflowlint.py
- docs/map/files-lib-4.md
- MASTER.md
- docs/map/files-lib-5.md
