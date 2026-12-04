---
id: T-7350
type: FIX
tier: M
status: captured
priority: normal
scope: [site/pages.py, site/build.py, site/sections.css, plugin/lib/sampo/works.py, plugin/lib/sampo/worksgrow.py, plugin/tests/test_site_gallery.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/live.py, plugin/lib/sampo/rune.py, plugin/lib/sampo/worksgallery.py, plugin/tests/test_live.py, plugin/tests/test_run.py, plugin/tests/test_genesis.py, plugin/web/live/index.html, plugin/web/live/live.css, plugin/web/live/works.html, plugin/web/live/works.js, plugin/web/live/works.css, site/works.js, plugin/lib/fmworksgallery.py, docs/map/files-lib-4.md, MASTER.md]
depends_on: []
source: discovered
created: 2026-11-27T13:14:28Z
updated: 2026-11-29T23:27:49Z
asked: derived
deferred_from: T-3111
inferred_deps: [T-3111]
inferred_why: T-3111: named in its request
batched_in: T-8415
---
# Review findings left on T-3111 after its fix rounds
## Raw request
> The lane pilot accepted T-3111 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/tests/test_live.py:1579 The live Works page's pick and veto buttons and the rank redraw after a verdict are never executed by a test: test_live asserts only substrings of works.js (lines 1579-1582 and 1600-1601) and drives the POST route directly, so a broken click handler pass
> - intent: LOW plugin/lib/sampo/worksgrow.py:440 The user's labels 'set the bar' only as prompt text: the one read of picks is worksgallery.bar() feeding the draft prompt, so a pick or veto never changes what works grow keeps, ranks or gates, which the user may have meant as the acceptance bar.
> - intent: LOW plugin/lib/sampo/worksgallery.py A verdict cannot be cleared: only pick or veto is accepted, so a work picked by mistake stays picked until it is vetoed, with no way back to unlabelled.
> - intent: LOW plugin/lib/sampo/rune.py:1417 A pick reaches main's Works page only when genesis live is on, so on a default machine the site never shows the user's verdicts and the user may not expect that.
> - intent: LOW plugin/tests/test_site_build.py:1017 The only browser check of the site's Works page (both themes, filter, large view) skips whenever no headless Chromium is found, which is the CI setting, so the site acceptance criterion is unverified there.
> - maintainer: MEDIUM plugin/tests/test_works_gallery.py:122 The AST fix closes the comment and string case, but the pin still passes when publish's decision is replaced by a constant: if rune.py:1828 becomes `works_now = False`, the `worksgallery.signature(...)` call at rune.py:1824 and the `lv.get('w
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
- 2026-11-27T13:14:28Z created
- 2026-11-29T23:27:49Z batched into T-8415
## Follow-ups captured
