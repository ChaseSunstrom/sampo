---
id: T-8197
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/shadow.py, plugin/lib/sampo/cost.py, plugin/tests/test_local_shadow.py, plugin/lib/sampo/models.py]
depends_on: []
source: discovered
created: 2026-11-29T19:52:38Z
updated: 2026-12-02T19:57:07Z
asked: derived
batched_in: T-8453
---
# Shadow lanes run on the user's LAN model and duty-capped local models, never on a dud: skip when no shadow model answers, count dud rows as not run
## Raw request
> Shadow builds run while local models are off: 59 of 59 since 2026-11-27 made no commit, 0 tokens, no model (2,097 s of pilot time); skip them and count dud rows as not run
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] shadow.pick() runs the shadow on the first idle server among the user's own LAN servers (own profiles, e.g. the local model on the LAN), then loopback servers only while local models here are on; none idle or up -> skip_reason 'no shadow model' and no pilot starts a build; argv pins that profile's name, never the bare 'local' profile — verify with `python3 plugin/tests/run.py test_local_shadow -k Pick`
- [ ] fm cost --local-parity counts a row with 0 tokens or no model as not run, never as matched, and prints the not-run count — verify with `python3 plugin/tests/run.py test_local_shadow -k Dud`
- [ ] a shadow on a loopback server here runs one at a time and at most 50% of any 10 minutes (the fuse: never at 100% here); an own LAN server has no such cap — verify with `python3 plugin/tests/run.py test_local_shadow -k Duty`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests: skip on local off and on no served model; dud rows excluded from matched  <- CURRENT
2. [ ] skip_reason reads the local-models switch and served_model(); parity rollup drops dud rows into a not-run count
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T19:52:38Z created
- 2026-11-29T20:11:05Z criterion 1 verify: `python3 plugin/tests/run.py test_local_shadow -k Skip` → `python3 plugin/tests/run.py test_local_shadow -k Pick`
- 2026-11-29T20:11:05Z criterion 1 text: shadow.skip_reason skips when local models are off or served_model() is empty, so a pilot never starts a shadow build then → shadow.pick() runs the shadow on the first idle server among the user's own LAN servers (own profiles, e.g. the local model on the LAN), then loopback servers only while local models here are on; none idle or up -> skip_reason 'no shadow model' and no pilot starts a build; argv pins that profile's name, never the bare 'local' profile
- 2026-11-29T20:11:07Z set tier=M, scope=['plugin/lib/sampo/shadow.py', 'plugin/lib/sampo/cost.py', 'plugin/tests/test_local_shadow.py', 'plugin/lib/sampo/models.py']
- 2026-11-29T20:11:07Z steer (user, 2026-11-29): local models and the user's LAN model may run shadow lanes. So the shadow picks an own LAN server first, loopback here only while local is on and duty-capped; skip only when no shadow model answers.
- 2026-11-29T20:11:12Z set title=Shadow lanes run on the user's LAN model and duty-capped local models, never on a dud: skip when no shadow model answers, count dud rows as not run
- 2026-11-29T23:28:32Z batched into T-8453
- 2026-11-30T02:01:29Z steer: folded into T-8500 (urgent). Main cause of the 65 dud shadows is T-7981 (child has no project), not only the loopback probe
## Follow-ups captured
- [ ] FEATURE: T-7026 follow-up: a shadow build runs the local model's code and tests unsandboxed (absolute paths reach ~/.ssh; only HOME and XDG are redirected, shadow.py _home_env). Run the shadow's tests under an OS sandbox (bwrap or unshare) when ava… (f-c2eec833 discovered) — whole text: audits/T-8197.finding-c2eec833.md
- [ ] FIX: project_folders also matches any folder named root-lanes-anything, so a separate repo whose path ends in -lanes-tools counts into this project's fm cost totals (cost.py project_folders, pre-existing from T-3921) (f-fc38a0b1 discovered)
- [ ] FIX: _transcripts_size and the lane walks raise OSError when a transcript is removed between the walk and getsize, on the Stop-hook path (cost.py _transcripts_size, pre-existing) (f-a662c8ed discovered)
