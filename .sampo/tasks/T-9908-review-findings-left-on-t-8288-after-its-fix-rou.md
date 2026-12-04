---
id: T-9908
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/control.py, plugin/lib/sampo/rollback.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/fmguard.py, plugin/lib/sampo/py.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/hooks.py, plugin/tests/test_evidence_tree.py, plugin/tests/test_lane_brief.py, plugin/tests/test_control.py, plugin/tests/test_env_restore.py, plugin/tests/test_lane_pilot.py, plugin/tests/test_hooks.py]
depends_on: []
source: discovered
created: 2026-12-02T05:15:27Z
updated: 2026-12-02T05:15:27Z
asked: derived
deferred_from: T-8288
inferred_deps: [T-8288]
inferred_why: T-8288: named in its request
---
# Review findings left on T-8288 after its fix rounds
## Raw request
> The lane pilot accepted T-8288 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/control.py:104 T-7070 asks that the ledger row not be written after the pin moves, but _move still writes the pin (line 104) before _ledger (line 106), so a crash or an OSError between the two leaves the pin moved with no row; the added lock and fsync do not change th
> - intent: LOW plugin/lib/sampo/callcards.py:2172 T-7696 asks that restore write back only the names the caller set, but this diff has no hunk in _bench_one (callcards.py:2167-2191) or hooks._fm_inline (hooks.py:2396-2417), and both already save and restore by name; the batch adds only tests and a CHAN
> - intent: LOW plugin/lib/sampo/lanepilot.py:862 A builder relaunched by lane recover (lanes.py:3156, _headless_spawn) gets a 4 h fix window (lanes.py:3187, BUILDER_WINDOW); after that its edits in a done, blocked, planned, deferred or captured lane are refused by the gate at hooks.py:6365, a time limi
> - edge: MEDIUM plugin/lib/sampo/py.py:114 After upgrade, an export made by the previous release under umask 002 holds plugin/lib/__pycache__ at mode 0775, which the new trusted_exec_tree rejects, so every pipeline verb under that pin prints 'missing or not trusted' and runs HEAD until someone runs a n
> - edge: LOW plugin/lib/sampo/pilotsig.py:1011 Two fix windows on one lane share one record file: the second open_fix_window replaces the digest, and close_fix_window unlinks the file whichever window owns it, so one holder's close or open revokes the other live token mid-session (for example a detache
> - edge: LOW plugin/lib/sampo/py.py:106 os.walk has no onerror, so a folder under plugin/bin or plugin/lib that it cannot list is skipped silently, and its files are never checked for ownership or group/world write, so trusted_exec_tree returns True for a tree with an unchecked writable file.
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
- 2026-12-02T05:15:27Z created
## Follow-ups captured
