---
id: T-5277
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/readme.py, plugin/lib/sampo/cli.py, plugin/tests/test_readme_draft.py, docs/map/files-lib-3.md]
depends_on: [T-5275, T-3733, T-5267]
source: user
created: 2026-11-19T06:13:24Z
updated: 2026-12-02T16:03:21Z
parent: T-4330
big_key: draft
big_sig: 47756738
harness_plan: big
batched_in: T-6791
---
# Diagram specs drafted from the repo real parts
## Raw request
> Child draft of T-4330 (Skills for any project): Diagram specs drafted from the repo real parts
## Interpretation
T-4330's Design, the interfaces this child touches:
- relied on: T-3703 (done: the readme-visuals skill and sampo readme plan, shots, diagram, check: readme.py plan 323, shots 501, load_spec 595, diagram 908, check 1054), T-4910 (done and merged: scannable READMEs, walls flagged by readme check), T-3733 (built in a workflow worktree, not merged: sampo panels plan, panels._arch, readme.scan parts, the board-panels skill and its routing, the pyapi, nodeq and gocli builders), T-3662 (done: the kit and sampo panels render), T-4327 (the milestone this one waits on: sampo panels qa is its child k9, plugin/lib/sampo/panelqa.py, not yet a task)
- note: T-4914 (built in its lane, not merged: readme check --prose, about 116 lines in readme.py and 7 in cli.py) touches the draft child files; whichever lands second rebases, no ordering needed
## Assumptions (confidence)
## Acceptance criteria
- [ ] readme.draft and sampo readme draft write an architecture and a flow spec for the four stackrepos fixtures; each passes readme.load_spec, every node cites a file that exists, groups are layers, every edge is a link the scan found (serves, enqueues, runs, reads and writes, a dependency), an existing spec is kept unless --force, and an empty repo writes nothing and says why — verify with `python3 plugin/tests/run.py test_readme_draft`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests in test_readme_draft.py over the four stackrepos fixtures and an empty repo  <- CURRENT
2. [ ] readme.draft over readme.scan(root, parts=True) and panels._arch, the draft action with --force on sampo readme, and the fmreadme map line
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:24Z created
- 2026-11-19T06:19:57Z set depends_on=['T-5275', 'T-3733', 'T-5267']
- 2026-11-26T01:51:19Z batched into T-6791
## Follow-ups captured
- [ ] FIX: FIX: T-3733 review (MEDIUM): _CELERY_TASK matches a bare `@task` or any `@x.task`, and _queues (line 459, `if tasks:`) builds a 'celery' queue with no check that celery is imported or depended on. An Invoke or Fabric tasks.py becomes a que… (f-5571b055 followup) — whole text: audits/T-5277.finding-5571b055.md
- [ ] FEATURE: Lone surrogates from repo or state text still raise on print with ensure_ascii=False in CLI prints (cli.py, doctor.py, tidy.py): give them one replace-safe print helper (f-abb6931c followup)
