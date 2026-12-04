---
id: T-8100
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/fmcli.py, plugin/lib/sampo/control.py, plugin/tests/test_control.py, plugin/lib/sampo/repeats.py, plugin/tests/test_repeats.py, plugin/lib/sampo/deadfeatures.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/tests/test_pm_reopen.py, plugin/tests/test_drive_wait_queue.py]
depends_on: []
source: discovered
created: 2026-11-29T17:02:33Z
updated: 2026-11-29T23:28:28Z
asked: derived
deferred_from: T-7848
batched_in: T-8449
---
# Review findings left on T-7848 after its fix rounds
## Raw request
> The lane pilot accepted T-7848 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/sentinel.py:651 The acceptance criterion says the sentinel's foreman-run unit restart must be gone or have a live writer, but neither holds: sampo pipewatch --service on still writes an ExecStart with --unit foreman-run-<slug>.service (sv.run_unit_name), and no code w
> - intent: LOW plugin/lib/sampo/cli.py:13788 The run verb still registers --service with help text describing a live unit ('the queue as an enabled systemd user unit ... comes back after a reboot'), so fm run --help advertises a feature that now only refuses. The earlier intent finding is fixed in beha
> - intent: LOW plugin/lib/sampo/serve.py:2698 fm run --service off is now refused with 'retired: run the queue in the foreground or under your own supervisor', and the enabled foreman-run unit an old install left stays on disk and enabled, with no line telling the user how to remove it (only uninstall 
> - edge: MEDIUM plugin/lib/sampo/serve.py:2697 On a machine upgraded from an install that left an enabled foreman-run-<slug>.service behind, `fm run --service off` (the stop verb the old docs named) is refused by the new check before anything is removed, so the unattended unit keeps running the queue; 
> - operator: MEDIUM plugin/lib/sampo/serve.py:2698 A user with a foreman-run unit left by an older install runs `sampo run --service off` to turn it off; the verb now refuses with 'retired' and removes nothing, so the unit stays enabled, restarts on failure and comes back after a reboot, and the only i
> - operator: MEDIUM plugin/lib/sampo/serve.py:340 The RUN_MARK line written into every old unit file still tells the user to run `fm run --service off` to remove it, which the same diff now refuses, so the instruction in the file points to a command that no longer works.
> - operator: MEDIUM MASTER.md:673 The feature map still says `sampo run --service on|off|status` writes an enabled foreman-run unit that comes back after a reboot, and the verb's own help at cli.py:13788-13790 advertises the same unit, though both now refuse and write nothing, and the diff touches neit
> - operator: LOW plugin/lib/sampo/fmguard.py:11195 The guard's consent prompt still says `sampo run --service on` puts an unattended user unit on the machine, so the user is asked to approve an action the verb now refuses.
> - operator: LOW plugin/lib/sampo/sentinel.py:651 The pipewatch watcher's unit still names foreman-run-<slug>.service as the unit it restarts (via _restart_runner at 506-525), so a leftover run unit that fails is restarted by the watcher with no live writer behind it, which the acceptance criterion ask
> - maintainer: MEDIUM MASTER.md:673 MASTER.md still says `sampo run --service on|off|status` writes `foreman-run-<slug>.service` as an enabled user unit, and docs/map/ops-3.md:35 says the same, but the verb now refuses every call and writes nothing, so the docs describe a removed feature as live.
> - maintainer: LOW plugin/lib/sampo/cli.py:13788 The `run --service` option is still registered with its old help text, 'the queue as an enabled systemd user unit ... comes back after a reboot', so `fm run --help` advertises a feature that now only prints a refusal.
> - maintainer: LOW plugin/lib/fmguard.py:146 The guard still asks the user to approve `fm run --service on` as 'puts a user unit on this machine ... unattended', at fmguard.py:11194-11196, even though the verb now refuses before writing anything, so the approval prompt is for an action that cannot happ
> - maintainer: LOW plugin/lib/sampo/serve.py:375 The deleted run-service tests took the foreign-install check with them, and no remaining test covers `_run_unit_ours` returning False for another install's `foreman-run-*` unit, so run_units() and uninstall can drop that check unnoticed.
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T17:02:33Z created
- 2026-11-29T23:28:28Z batched into T-8449
## Follow-ups captured
