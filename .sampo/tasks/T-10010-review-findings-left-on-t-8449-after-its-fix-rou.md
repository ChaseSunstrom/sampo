---
id: T-10010
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/agents/fm-resolver.md, plugin/lib/fmcli.py, plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/control.py, plugin/lib/sampo/deadfeatures.py, plugin/lib/sampo/friction.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lane_overlap.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/outside.py, plugin/lib/sampo/readme.py, plugin/lib/sampo/repeats.py, plugin/lib/sampo/train.py, plugin/lib/sampo/wardhead.py, plugin/tests/test_cli_speed.py, plugin/tests/test_control.py, plugin/tests/test_defect_classes.py, plugin/tests/test_drive_wait_queue.py, plugin/tests/test_friction.py, plugin/tests/test_guard.py, plugin/tests/test_help.py, plugin/tests/test_hooks.py, plugin/tests/test_land_merged.py, plugin/tests/test_lane_land.py, plugin/tests/test_outline_first.py, plugin/tests/test_outside.py, plugin/tests/test_pm_reopen.py, plugin/tests/test_private_sink_inventory.py, plugin/tests/test_repeats.py, plugin/tests/test_verify_check.py, plugin/tests/test_ward_head.py]
depends_on: []
source: discovered
created: 2026-12-02T10:35:39Z
updated: 2026-12-02T10:35:39Z
asked: derived
deferred_from: T-8449
inferred_deps: [T-8449]
inferred_why: T-8449: named in its request
---
# Review findings left on T-8449 after its fix rounds
## Raw request
> The lane pilot accepted T-8449 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM CHANGELOG.md:397 AC8 asks CHANGELOG.md to record `sampo cost --sessions` before and after the prompt-outline change, but the diff has no CHANGELOG.md hunk, and the verify grep still matches existing lines 397 and 849 (plus 2161, 2165, 2778, 3020), so the criterion passes with no new e
> - intent: MEDIUM plugin/lib/sampo/serve.py:341 T-8100 asks that RUN_MARK stop telling the user to run the refused command, but RUN_MARK still reads "`fm run --service off` removes it" while serve.py:3118-3119 refuses every --service value, including off, so the marker in an older install's unit points
> - intent: MEDIUM plugin/lib/sampo/sentinel.py:531 The T-8100 sentinel item (the restart remedy still starts the retired foreman-run unit) is not addressed: the only sentinel hunk changes the failure note text (lines 531-539), so a failed foreman-run unit is still restarted by the remedy while the note
> - intent: MEDIUM plugin/lib/sampo/cli.py:11131 The task finish usage example still ends in --audit "self-review: edge and adversary lenses on the diff", a self-review placeholder, so the example still shows the self-audit form that the T-8047 finding (cli.py:10705, --audit alone accepted as self audit
> - intent: MEDIUM docs/map/files-lib-6.md:17 The T-8056 MEDIUM (a pure-insertion union kept without tests) is not in the diff: the file list has no docs/map/files-lib-6.md hunk and no test covers that union, so the request is only partly done.
> - intent: LOW Several requested LOW and MEDIUM items have no hunk in the diff: serve.py:2697-2698 (old unit left enabled after the refusal), serve.py:375 (foreign-install check untested), fmguard.py:146 and 11195 (consent prompt for a refused action), cli.py:14206 (help_call writes events.jsonl for wo
> - adversary: MEDIUM plugin/lib/sampo/wardhead.py:199 _public_text replaces only this machine's exact home path, where the old redact_local also turned any /home/<name> or /Users/<name> into ~ and Claude's -home-<name>- folder form into -home-~-; so a row whose project is "-home-~-projects-zebra" o
> - adversary: LOW plugin/lib/sampo/train.py:937 _bound_stmts has no branch for ast.TypeAlias (Python 3.12 `type X = ...`), so a module-level binding made by a type statement, including one nested in an if or try block, is not reported and a shadow of an existing name goes undetected.
> - edge: MEDIUM plugin/lib/sampo/hooks.py:4240 When the first named file's note already uses about 2400 of the 2500-character PROMPT_OUTLINE_BUDGET, the second big file's smallest possible note (header plus tail, over 100 characters) does not fit, so _unclaim at 4241 gives its once-a-session claim back
> - edge: LOW plugin/lib/sampo/hooks.py:4221 The claim is taken before smap.outline (4221-4222) and is kept when the parse raises OSError or RecursionError (4223-4226), so a file that is briefly unreadable during a concurrent rewrite in another session gets no outline for the rest of the session, where 
> - operator: MEDIUM plugin/lib/sampo/sentinel.py:665 `sampo pipewatch --service on` is not refused and writes a watcher unit running `--unit foreman-run-<slug>`, so when a retired `foreman-run-<slug>.service` left by an older install fails, `_restart_runner` (sentinel.py:514-527, no name check) restart
> - operator: MEDIUM CHANGELOG.md:207 The prompt-outline change (T-8030/T-8043: once-a-session claim, one capped note, agent- regex) has no CHANGELOG entry and CHANGELOG.md is not in the diff, so the AC8 grep for 'cost --sessions' passes only on pre-existing lines (397, 849, 2161, 2165, 2778, 3020) and 
> - operator: LOW plugin/lib/sampo/hooks.py:4240 When a file's note never fits the budget, `_unclaim` (hooks.py:4241) removes the once-a-session marker, so each later prompt that names that file runs `smap.outline` on it again, contrary to the 'not re-parsed each prompt' criterion (e.g. with a budget of
> - maintainer: MEDIUM plugin/lib/sampo/wardhead.py:199 _public_text reimplements a subset of core.redact_local (only this machine's home and the private terms) and drops redact_local's /home/<name>, /Users/<name> and -home-<name>- handling, so an export row with the path ~/x keeps the other use
> - maintainer: LOW plugin/lib/sampo/train.py:969 The match-guard walrus branch (`if c.guard is not None: walrus(c.guard)`) and the walrus in a match subject are untested: the test_train case dict has no guard or subject case, so deleting these lines leaves every test green.
> - maintainer: LOW plugin/lib/sampo/hooks.py:3766 The builder-lane guard now uses agent-[0-9a-f]{8,64} while _visiting (hooks.py:6478) and lanes.py:2698 still use agent-[\w-]{4,64}, so a worktree named agent-f1x2e3d4 is a builder lane to _visiting but gets its prompt outline here; the divergence is com
> - maintainer: LOW plugin/lib/sampo/sentinel.py:539 The retired-unit check hard-codes the literal prefix "foreman-run-" instead of deriving it from serve.run_unit_name (serve.py:355-356) and the unit regex at serve.py:367, so a change to the unit naming silently stops the note from being added.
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
- 2026-12-02T10:35:39Z created
## Follow-ups captured
