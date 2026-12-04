---
id: T-10031
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/agents/fm-resolver.md, plugin/lib/fmcli.py, plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/control.py, plugin/lib/sampo/deadfeatures.py, plugin/lib/sampo/friction.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lane_overlap.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/outside.py, plugin/lib/sampo/readme.py, plugin/lib/sampo/repeats.py, plugin/lib/sampo/train.py, plugin/lib/sampo/wardhead.py, plugin/tests/test_cli_speed.py, plugin/tests/test_control.py, plugin/tests/test_defect_classes.py, plugin/tests/test_drive_wait_queue.py, plugin/tests/test_friction.py, plugin/tests/test_guard.py, plugin/tests/test_help.py, plugin/tests/test_hooks.py, plugin/tests/test_land_merged.py, plugin/tests/test_lane_land.py, plugin/tests/test_outline_first.py, plugin/tests/test_outside.py, plugin/tests/test_pm_reopen.py, plugin/tests/test_private_sink_inventory.py, plugin/tests/test_repeats.py, plugin/tests/test_verify_check.py, plugin/tests/test_ward_head.py]
depends_on: []
source: discovered
created: 2026-12-02T12:32:17Z
updated: 2026-12-02T12:32:17Z
asked: derived
deferred_from: T-8449
inferred_deps: [T-8449]
inferred_why: T-8449: named in its request
---
# Review findings left on T-8449 after its fix rounds
## Raw request
> The lane pilot accepted T-8449 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM CHANGELOG.md:849 The acceptance check `grep -n 'cost --sessions' CHANGELOG.md` already matches pre-existing lines (397, 849, 2161, 2778, 3020) on the unmodified tree, so it passes without any before/after record, and no CHANGELOG line names T-8030, T-8043 or T-8449, so the requested s
> - intent: MEDIUM plugin/lib/sampo/hooks.py:3837 The request's item that the is_work_request gate drops question prompts that name a file is unaddressed: the gates at hooks.py:3750 and 3837 are unchanged, core.is_work_request still requires a leading work verb, and no acceptance criterion or test cover
> - intent: LOW plugin/lib/sampo/hooks.py:3843 The request's item that the outline budget raises the per-prompt ceiling to 2900 is not changed: PROMPT_OUTLINE_BUDGET stays 2500 beside PROMPT_BUDGET and the comment at 3842-3843 still states the combined ceiling, so the one-note cap does not address the c
> - intent: LOW plugin/lib/fmguard.py:11512 The consent prompt for sampo run --service on still tells the user it puts a user unit on the machine, although the verb is now refused (serve.py:3122), so the user is asked to approve an action that cannot happen.
> - intent: LOW plugin/lib/sampo/cli.py:11180 The usage_example change is not limited to the task finish example the request asked for: every verb without a USAGE_EXAMPLES entry now gets lowercase placeholders and the number 1 for int arguments, so a required positional named NAME prints as name instead
> - operator: MEDIUM plugin/lib/sampo/serve.py:3122 After this change `sampo run --service off` is refused with the 'retired' message and removes nothing, and `_remove_run_units` is called only from setup.py:482 (cmd_uninstall), so a unit an older install left (`foreman-run-<slug>.service`, enabled, Res
> - operator: MEDIUM CHANGELOG.md The branch adds no CHANGELOG entry for the prompt-outline change (T-8030/T-8043), the T-8100 retirement or the T-8014 export change, so the before and after `sampo cost --sessions` numbers the acceptance criterion asks for are not recorded, and the criterion's grep pass
> - operator: LOW plugin/lib/sampo/hooks.py:4226 The floor check passes while the real k=0 note is longer by the digits of the file's total and def count (at least 2 chars for a BIG_READ file), so when a file's k=0 note misses the remaining budget it is parsed by smap.outline (line 4232) and its claim i
> - maintainer: MEDIUM plugin/lib/sampo/hooks.py:4251 The note-None unclaim (_unclaim at hooks.py:4251) is covered by no test: the budget-0 test (test_hooks.py:2105) returns at the floor check (hooks.py:4226) before any claim, and the wide-budget test (test_hooks.py:2184) asserts only this prompt's outp
> - maintainer: MEDIUM plugin/tests/test_hooks.py:2144 test_prompt_outline_a_floor_that_fits_but_a_real_k0_note_would_not_is_not_parsed uses budget len(old_floor)+1, which the floor check at hooks.py:4226 rejects first (the new floor is 8 characters longer), so it passes without reaching the k=0 path it
> - maintainer: LOW plugin/lib/sampo/hooks.py:4224 The note template is written twice, as the floor literal at hooks.py:4224-4225 and as the note at 4240-4246, so a reword of the header at 4240 leaves the floor's copy stale and the floor stops being the lower bound the skip relies on.
> - maintainer: LOW plugin/lib/sampo/wardhead.py:208 _public_text re-implements the home and Claude-folder steps of core.redact_local by hand, the same duplication that let the _AT guard go missing once; a later change to redact_local's home rules will not reach the export.
> - maintainer: LOW plugin/lib/sampo/train.py:969 `for c in s.cases:` makes c a local of walk() and shadows the module alias `from sampo import core as c` (train.py:34); nothing in walk uses the alias today, but any later c. use in walk raises UnboundLocalError.
> - maintainer: LOW plugin/lib/sampo/sentinel.py:520 The sentinel hardcodes the unit prefix foreman-run- that serve.py builds at serve.py:359 and matches at 367-370, so a rename in serve makes this guard match nothing and a retired unit is restarted.
> - maintainer: LOW plugin/lib/sampo/hooks.py:4186 The claim path os.path.join(c.state_dir(), sessions, sid.key) is now built in three places (hooks.py:3857, 4146, 4186), so _unclaim can remove a path that _first_time did not create if one copy changes.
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
- 2026-12-02T12:32:17Z created
## Follow-ups captured
