---
id: T-5979
type: SECURITY
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T20:51:04Z
updated: 2026-12-03T08:30:07Z
asked: derived
---
# Pilot builder: verify whether --disable-slash-commands also blocks --agent/--plugin-dir…
## Raw request
> Pilot builder: verify whether --disable-slash-commands also blocks --agent/--plugin-dir agents (Ward blocked T-5706's probe); if it doesn't, add it to the pilot's argv so a lane's .claude/skills|commands|agents never load; if it does, load the lane without --add-dir or probe the way _guard_denies does
## Interpretation
Reading 1 (chosen): the pilot builder/resolver launch (pilotsig._headless, argv built at pilotsig.py ~1111) passes the lane by --add-dir without --disable-slash-commands (ideas.harden is not applied; test_child_launch ALLOWED says so), so a lane's .claude/skills|commands|agents can load into it; settle by a probe whether the flag also blocks --agent/--plugin-dir agents, then close the hole either way. Reading 2 (ruled out): change the read-only children (ideas.child_cmd, auditrun) - they already carry the flag via ideas.harden (test_child_launch asserts it). Reading 3 (ruled out): lanepilot.fix_argv - it already goes through ideas.harden.
## Assumptions (confidence)
## Acceptance criteria
- [ ] The pilot builder argv from pilotsig._headless never lets a lane's .claude skills, commands or agents load: it carries --disable-slash-commands or has no --add-dir — verify with `python3 plugin/tests/run.py test_pilotsig -k LaneConfig`
- [ ] The headless-launch inventory states the pilot builder's real hardening, and the child-launch scan still passes — verify with `python3 plugin/tests/run.py test_child_launch`
## Non-goals
## Approach (options → choice → why)
Option 1: add --disable-slash-commands to the _headless argv unconditionally; likely outcome: closes the hole in one line, but if the flag also drops --agent sampo:fm-builder / --plugin-dir agents every pilot run dies at start. Option 2: use-what-exists: pass the argv through ideas.harden like fix_argv; same flag, same risk as Option 1. Option 3: do-less: only note it in ALLOWED; fails if a lane plants .claude/agents or skills, which then load into a bypassPermissions run. Option 4: probe first with a throwaway headless run built by ideas.run_child with the flag plus --agent/--plugin-dir (the Ward refuses the same probe typed by hand, so run it from code or a test helper, not a shell line), then choose: flag works with agents -> Option 1; flag blocks agents -> drop --add-dir (the prompt already names the lane by absolute path and the cwd is a scratch folder) or add the lane only via the guard's own allow rules; fails if the probe cannot run (no claude, no auth), then fall back to Option 5: keep the flag out and drop --add-dir only when _permission_mode is bypassPermissions (the guard already bounds writes to the lane). Choice 4 (70%): the one pinning test accepts either closure (flag present or no --add-dir), so the probe decides the branch and the test stays green on both.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first: in plugin/tests/test_pilotsig.py class LaneConfig add test_a_lane_s_skills_commands_and_agents_never_load_into_the_run (plant .claude/skills, commands, agents in the lane via self.plant style put(); run self.run_headless(); assert '--disable-slash-commands' in argv or '--add-dir' not in argv, and that --agent and --plugin-dir are still in argv); run it red.  <- CURRENT
2. [ ] Probe from code, not a shell line: a small helper script in the lane (not committed) launching ideas.run_child with --agent sampo:fm-builder --plugin-dir <plugin> --disable-slash-commands and a one-turn haiku prompt under a 0.2 USD cap; record whether the agent loads (log it in the task via sampo task log). If the probe cannot run, take Option 5.
3. [ ] Edit plugin/lib/sampo/pilotsig.py _headless per the probe: flag in argv (via ideas.harden or READ_ONLY_FLAGS) when agents survive it, else drop --add-dir with the prompt naming the lane path; update the docstring.
4. [ ] Update the ALLOWED entry for pilotsig.py::_headless in plugin/tests/test_child_launch.py (and its line ~375 reason) to match, run test_pilotsig and test_child_launch green, note the probe result in docs/map/files-lib-2.md.
## Resume here
## Docs impact
## Verification evidence
- (ac 2) `python3 plugin/tests/run.py test_child_launch` → ✗ exit 124 (timed out after 476.268s) · run.py: got a CPU slot after 94 s / timed out after 476.268s [ran] [world c30dcdb9a4] (2026-12-03T08:11:54Z)
- (ac 2) `python3 plugin/tests/run.py test_child_launch` → ✗ exit 124 (timed out after 537.382s) · run.py: waiting for a CPU slot, 5 s / timed out after 537.382s [ran] [world c30dcdb9a4] (2026-12-03T08:30:07Z)
## Log
- 2026-11-22T20:51:04Z created
## Follow-ups captured
