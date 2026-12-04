**Verdict:** approve with nits. The core.py change is correct and the test edits follow trunk's new behaviour. I could not run any tests (no execution tool), so the four criteria are not verified green.

## lens: intent
- LOW — plugin/tests/test_profile.py:93 — both subagent asserts (:93, :157) now pass a non-project `cwd`, so no test covers a subagent started in a managed project, where T-6813 adds a Cards line (CHANGELOG.md:156). A regression that adds profile text there would pass. Fix: add an assertion for the project case with its exact expected text. PLAUSIBLE (not run). siblings: test_profile.py:157

## lens: adversary: ok
No finding. The diff adds no subprocess, path or sink. typed() (helpers.py:662) clears FOREMAN_NO_PROMPT_MAC, but the key comes from the FORKCLI_KEYFILE shim (helpers.py:60-83, set at :668), not the account key.

## lens: edge: ok
No finding. `lazy` compiles on first use and caches `search` (core.py:174-185) with the same flags, so cost.py:1515 pays no extra per-call cost. A bad pattern now fails at first use, not import; test_core.py:1948-1967 checks every deferred pattern.

**Acceptance criteria** (none run, all not verifiable from code):
- StatuslineUi: the fixture now has a capability spec (test_statusline_ui.py:80-82); the fatal/amber assertion remains (:91-93).
- Profile: the cwd edits match the Cards-by-cwd rule (hooks.py:10580).
- Urge: typed() is the helper test_steer_two_questions.py:140 already uses.
- LazyPatterns: by grep, SQUASH_LANDING (core.py:2212) was the only module-level re.compile in core, hooks and fmguard; transitive imports unchecked.
- The criteria cover the four named classes, not "trunk green".

**Implicit decisions:** tests follow trunk's new behaviour (T-6589, T-6813, T-4979) rather than reverting it; the plan has no step for the three test files; no CHANGELOG line (lands write one from commit subjects, CHANGELOG.md:257). Files vs steps: core.py:2212 is step 1. Git's `landed_change` label is the hunk header; the edit sits outside its body (core.py:2186-2209). Pre-audit items are dismissed: docs/map and steer.py need no edit (steer.py:298 already has T-4979).

**Not checked:** test execution, the full suite, transitive imports of hooks, Windows. No threat model or destructive sinks were supplied.

**Noticed:**
- helpers.py:662: typed() re-enables the MAC path in the hook. A child whose env drops PYTHONPATH would open ~/.config/sampo/selfgate.key (selfgate.py:328-332). Pre-existing.
- test_drive_wait.py:55 and test_drive_plan_left.py:37 still send unsigned prompts through hook(); check they are green.
- The builder's lens pass is missing.
