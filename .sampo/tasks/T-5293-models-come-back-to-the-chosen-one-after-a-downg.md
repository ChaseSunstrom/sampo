---
id: T-5293
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/modelup.py, plugin/lib/sampo/night.py, plugin/tests/test_model_current.py]
depends_on: [T-5048, T-5265, T-5291]
source: user
created: 2026-11-19T06:13:41Z
updated: 2026-11-26T01:51:19Z
parent: T-4334
big_key: c1
big_sig: c6a000a0
harness_plan: big
batched_in: T-6790
---
# Models come back to the chosen one after a downgrade and stay newest unattended
## Raw request
> Child c1 of T-4334 (Always current): Models come back to the chosen one after a downgrade and stay newest unattended
## Interpretation
T-4334's Design, the interfaces this child touches:
- note: done, relied on: T-3742 models.newest (plugin/lib/sampo/modelup.py target_model line 75, apply_newest 94, after_stop 325; hooks.py 5329 to 5434; setup._model_step 131 and fix_model 143; doctor.check_model_alias 2112)
- note: in flight, relied on (slices of T-3854): T-5048 rules file sampo.md (lane edits setup.py, night.py, agents.py, hooks.py, doctor.py, test_docs.py, MASTER.md, docs/map/files-1.md, plugin/skills/improve/SKILL.md); T-5059 mods/sampo-ui (lane edits release.py, test_release.py, test_rename_scan.py, test_settings.py, test_docs.py, install.sh, README.md, MASTER.md, docs/map/ops-3.md); T-5060 home and slug helper (the hooks, fmguard and the native fast path find the home sampo first); T-5061 migrate home rewrites pointers; T-3957 the demo recorder (lane edits test_rename_scan.py); T-3854 step 4 runs the move on this machine at a quiet moment
- note: not in this milestone, for capture: names Sampo writes into a project or the machine outside its home: .claude/rules/foreman-lessons (recall.py 1120, 1211), .cursor/rules/foreman.mdc (cost.py 1789), the foreman-night and foreman-tick systemd unit names (night.py 199, doctor.py 886, foresight.py 227, serve.py 25), the foreman-home export file name (home.py 396), the state fallbacks under XDG state and the temp folder (core.py 422, fastbuild.py 264), the friction review prompt home path (friction.py 399)
## Assumptions (confidence)
## Acceptance criteria
- [ ] with a pin set a downgraded session is sent /model with the pin (SDK set_model the pin), with none the alias of the model it fell from, and the band names that way back; the daily refresh puts a drifted settings.json model back to its alias or pin and Codex to its newest at most once a day per machine (one stamp under the home however many projects tick), logs model_repin in the ledger of the project whose tick ran it and model_back for a session switched back, and changes nothing with models.newest off — verify with `python3 plugin/tests/run.py test_model_current`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests on a scratch HOME: the way back with and without a pin, the band text, the machine-wide daily stamp across two projects, newest off  <- CURRENT
2. [ ] modelup.way_back through target_model, used by _send and downgraded(); modelup.daily(p) calling setup.fix_model from the night tick, with the model_repin and model_back events
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:41Z created
- 2026-11-19T06:20:04Z set depends_on=['T-5048', 'T-5265', 'T-5291']
- 2026-11-26T01:51:19Z batched into T-6790
## Follow-ups captured
