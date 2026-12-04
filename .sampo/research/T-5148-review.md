# T-5148 reviewer pass (sampo:fm-reviewer, first round)

Verdict: changes needed. Verified by reading, then fixed with tests (129 tests green):

- edge MEDIUM: _play dropped the text tail after an animation element (<text>Hi<animate/> there</text> framed to "Hi"). Fixed: _drop keeps the tail.
- adversary LOW: a namespaced attribute (p:calcMode) passed the local-name allow-list and was read as unset (silently linear). Fixed: prefixed names on animation elements are refused by name.
- edge LOW: frame() did not check that t is finite. Fixed: ValueError "finite".
- intent LOW: terminal draws phase 0 only. Decided (documented in docs/map/files-lib-3.md), not changed.

Not run by the reviewer: the test suite, the render, AC2 for the 10 kinds over a 3600 s loop (pinned by name in test_panel_motion), and the _s() rounding path (checked by a render: 940 lines, no refusals).
