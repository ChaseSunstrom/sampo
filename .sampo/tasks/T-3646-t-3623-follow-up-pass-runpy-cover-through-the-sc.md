---
id: T-3646
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/playbooks.py, plugin/lib/sampo/bench.py, plugin/tests/test_playbook_check.py]
depends_on: []
source: discovered
created: 2026-11-07T11:14:59Z
updated: 2026-12-02T10:25:10Z
done_in: T-9215
---
# T-3623 follow-up: pass RUNPY_COVER through the scrubbed envs of playbooks._run and the…
## Raw request
> PERFORMANCE: T-3623 follow-up: pass RUNPY_COVER through the scrubbed envs of playbooks._run and the bench -I children so ~7 more costly classes record files instead of the whole tree (test_docs Fences/Site, test_lanes SelfChangeGate/RaceEvidence/DesignRace, test_cli_speed ForkServer/ImportAudit), and trace what sets '*' for PreToolUse, AuditPrep, BoardVerbs, GenesisScorecard, Examples (not a logged subprocess)
## Interpretation
- Reading 1 (chosen): pass RUNPY_COVER through the scrubbed env of playbooks._run (playbooks.py ~191) and the bench -I children (bench.py ~615), so the costly classes record files instead of the whole tree. - Reading 2 (ruled out): drop the env scrub. Ruled out: the scrub keeps secrets out of child processes.
## Assumptions (confidence)
## Acceptance criteria
- [ ] playbooks._run passes RUNPY_COVER to its child — verify with `python3 plugin/tests/run.py test_playbook_check`
- [ ] a costly class records files, not the whole tree — verify with `python3 plugin/tests/run.py test_cli_speed.ForkServer`
## Non-goals
## Approach (options → choice → why)
- Option A (chosen, 85%): add RUNPY_COVER to the keys the scrubbed env keeps, in both places. - Option B: set RUNPY_COVER in run.py only. Rejected: the children are separate processes with a scrubbed env. - Option C: stop scrubbing. Rejected: secrets risk. - use-what-exists: run.py (~3329) already sets RUNPY_COVER. - do-less: trace what sets '*' for the classes in the request and stop there. Rejected as the sole step: the env pass is the fix.
## Risks and rollback
A child that inherits RUNPY_COVER writes a cover file into the tree if the path is wrong. Rollback: remove the key.
## Execution prompt
## Steps
1. [ ] Red first: in plugin/tests/test_playbook_check.py add a case that asserts RUNPY_COVER reaches the child env; it fails now because the scrub drops it.  <- CURRENT
2. [ ] In plugin/lib/sampo/playbooks.py and plugin/lib/sampo/bench.py keep RUNPY_COVER in the scrubbed env.
3. [ ] Run test_playbook_check and test_cli_speed.ForkServer and check the cover record lists files.
4. [ ] Close with `sampo task finish` and the lens 'edge: a run without RUNPY_COVER set still works'.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-07T11:14:59Z created
- 2026-11-07T11:27:17Z also: record DevTools navigate targets (helpers.devtools, shot.py Browser.load) as reads so the browser classes (small_cards, CardsPage, ExamplesRendered) stop recording the whole tree (T-3623 review kept them blind)
- 2026-12-01T03:52:10Z set scope=['plugin/lib/sampo/playbooks.py', 'plugin/lib/sampo/bench.py', 'plugin/tests/test_playbook_check.py']
- 2026-12-01T03:54:34Z batched into T-9215
- 2026-12-02T10:25:10Z done in T-9215 (batch)
## Follow-ups captured
