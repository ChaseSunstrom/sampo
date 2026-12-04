---
id: T-5119
type: PERFORMANCE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/watch.py, plugin/tests/test_git_kept_hooks.py]
depends_on: [T-5106, T-5118]
source: user
created: 2026-11-19T06:10:37Z
updated: 2026-11-26T01:51:10Z
parent: T-4312
big_key: gitkepthooks
big_sig: 5759db30
harness_plan: big
batched_in: T-6774
---
# The context hooks and fm ui share the kept git answers
## Raw request
> Child gitkepthooks of T-4312 (Ten percent CPU at a hundred agents): The context hooks and fm ui share the kept git answers
## Interpretation
T-4312's Design, the interfaces this child touches:
- decision: no two children share a file in one wave: cli.py is verbcpu, then forecastcli, then gitkept; hooks.py is proccpu, then gitkepthooks; run.py is spawns, then fanoutgate
## Assumptions (confidence)
## Acceptance criteria
- [ ] a SessionStart or UserPromptSubmit hook that asks a ref-only git question the last call asked, refs standing still, starts no git, a moved ref asks again, and fm ui keeps its answers through gitkept.kept in the same cache file — verify with `python3 plugin/tests/run.py test_git_kept_hooks`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write test_git_kept_hooks counting git processes, then gitkept.kept around session_start and the prompt hook, and watch._git_kept as a call to it  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:37Z created
- 2026-11-26T01:51:10Z batched into T-6774
## Follow-ups captured
- [ ] PERFORMANCE: the steer meter's recurrence tick (about every 10 min) parses every brief and the archive once per recurring group (steerrecur.py:139, _open_for and _filed_at with include_archive=True): load the briefs once per tick and filter in memory; … (f-099d9697 followup) — whole text: audits/T-5119.finding-099d9697.md
- [ ] PERFORMANCE: Builder leases claim whole files (hooks.py::*, fm-builder.md::*), so builders adding new functions to hooks.py block each other and stop (T-5600 stopped at step 1 on five holders): lease by function or region, and a new function never conf… (f-9ad73460 discovered) — whole text: audits/T-5119.finding-9ad73460.md
- [ ] FIX: a render run clears a terminal edit by stem substring (git diff -- watch.py counts) and by a run start time (a run started before the edit counts); core._need_tui shares the rule (f-24dae5b9 discovered)
