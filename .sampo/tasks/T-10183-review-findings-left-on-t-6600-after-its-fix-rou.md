---
id: T-10183
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/live.py, plugin/web/live/live.js, plugin/lib/sampo/release.py, plugin/lib/fmguard.py, plugin/lib/sampo/setup.py, plugin/lib/sampo/bus.py, plugin/lib/sampo/examhard.py, plugin/tests/test_exam_hard_grade.py, plugin/tests/test_setup.py, plugin/tests/test_release.py, plugin/tests/test_live.py, plugin/tests/test_live_page.py, plugin/tests/test_wrapper_sets.py, plugin/lib/sampo/cli.py, plugin/tests/test_bus.py]
depends_on: []
source: discovered
created: 2026-12-02T19:39:46Z
updated: 2026-12-02T19:39:46Z
asked: derived
deferred_from: T-6600
---
# Review findings left on T-6600 after its fix rounds
## Raw request
> The lane pilot accepted T-6600 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/bus.py:1171 The fix delta pins REMOTE_FM to the constant $HOME/.claude/sampo/plugin/bin/fm for every machine, so a machine still on ~/.claude/foreman (home not moved) now stores the sampo path for each new `fm conductor remote add`; the base at d566f9 stored the forem
> - intent: LOW CHANGELOG.md:13 The entry says the remote fm path follows the home's real name, which the fix delta made false because the default is now a constant sampo path.
> - edge: MEDIUM plugin/lib/sampo/bus.py:1171 On an unmoved home (only ~/.claude/foreman exists, no ~/.claude/sampo), `fm conductor remote add box user@host` now stores the fixed default `$HOME/.claude/sampo/plugin/bin/fm` (REMOTE_FM, used at bus.py:1259-1262), which does not exist on an unmoved remote,
> - edge: LOW plugin/lib/sampo/setup.py:39 HOME_NAME comes from c._default_home(), which ignores FOREMAN_HOME, while foreman_home() honours it (core.py:390), so with FOREMAN_HOME set to another folder the CLAUDE.md block names ~/.claude/<name>/MASTER.md, a path that is not the real home.
> - operator: MEDIUM plugin/lib/sampo/bus.py:1171 The fix made REMOTE_FM a fixed sampo path, so `fm conductor remote add NAME host` on a machine whose home is still ~/.claude/foreman now stores "$HOME/.claude/sampo/plugin/bin/fm" (bus.py:1259-1262, written at 1272). A remote still on ~/.claude/foreman t
> - operator: LOW CHANGELOG.md:13 The changelog still says "the remote fm path follow the home's real name", but REMOTE_FM is now a fixed sampo path and the code comment says it never follows the home name, so the entry describes behaviour the code no longer has.
> - maintainer: MEDIUM plugin/tests/test_bus.py:1644 On a machine whose home is still ~/.claude/foreman, bus.REMOTE_FM is the sampo path (bus.py:1171 is a literal), and the test at 1644-1646 pins that. The HomeName docstring at line 1624 and the T-5543 criterion say the remote fm path names the home thi
> - maintainer: LOW CHANGELOG.md:13 The entry says the remote fm path follows the home's real name, but bus.py:1171 now hard-codes the sampo path and its comment says it never follows the home name.
> - maintainer: LOW plugin/tests/test_bus.py:1639 test_a_moved_home_is_named_sampo asserts the fm path, which no longer depends on the home (a literal at bus.py:1171), and repeats the same literal assertion as line 1646, so its name claims home-naming it does not test.
> - maintainer: LOW plugin/lib/sampo/setup.py:382 cmd_install repeats the fm_links merge expression that record_links already uses at line 323, so the two writers can drift.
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
- 2026-12-02T19:39:46Z created
## Follow-ups captured
