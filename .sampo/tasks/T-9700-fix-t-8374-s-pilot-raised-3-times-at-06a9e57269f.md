---
id: T-9700
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T22:07:39Z
updated: 2026-12-01T22:07:39Z
asked: derived
trigger: lane-exception
trigger_key: d772dd17768713a9
inferred_deps: [T-8374, T-9029]
inferred_why: T-8374: named in its request; T-9029: named in its request
---
# FIX: T-8374's pilot raised 3 times at 06a9e57269f0: the land stopped asking there
## Raw request
> FIX: T-8374's pilot raised 3 times at 06a9e57269f0: the land stopped asking there
> lane exceptions: T-8374
> CONTEXT: lane ~/.claude/foreman.lanes/T-8374 at 06a9e57269f0. Lens findings and reason: intent: MEDIUM plugin/lib/sampo/lanes.py:6263 T-7008 asked for a per-launch heartbeat or agent-id check, but the diff drops the land-based expiry and adds neither, so a builder with no builder_proc (…; intent: LOW CHANGELOG.md:13 The CHANGELOG line says a stale launch 'expires only once its builder has stopped', but _stale_stamp expires a stamp with no builder_proc by age alone, and the logged T-83…; intent: LOW plugin/lib/sampo/core.py:11338 Unrequested global change: the _INSTRUCTION screen gains a sentence-start 'always/never/must/do not <word>' rule, case-insensitive via (?i), and defang is c…; intent: LOW plugin/lib/sampo/train.py:6379 The WHY-NOT-CAUGHT row still lands as 'none: not given by the lane's builder (drafted by the land; …)' while the lesson and docs rows are drafted, so the 'n…; intent: LOW plugin/lib/sampo/train.py:6371 A land whose builder left out a LESSON now refuses the lane when Haiku cannot answer (no claude on PATH, budget spent, paused), where it used to land with a…; edge: LOW plugin/lib/sampo/closewriter.py:81 A lane that changes a non-ASCII docs file such as docs/café.md gets no docs summary from the model, because _head_of_output runs git log without core.quot…; edge: LOW plugin/lib/sampo/closewriter.py:83 The lane diff is read with -p and no --no-color, and _head_of_output keeps HOME, so a user gitconfig with color.ui = always puts ANSI colour codes into th…; edge: LOW plugin/lib/sampo/closewriter.py:199 write() does not memoize a failed model answer, although the _WRITTEN comment at line 176 promises one model call per lane head per process. In one lane …; adversary: MEDIUM plugin/lib/sampo/core.py:11345 The new imperative screen only matches a modal or 'push … main' when it opens a line or follows [.:;!?] and spaces, so 'Then never push to main' or 'O…; adversary: LOW plugin/lib/sampo/core.py:11345 The new clause '(?:^|[.:;!?][ \t]+)[ \t]*' has two adjacent space-class quantifiers, so a '.' followed by a long run of spaces makes _INSTRUCTION.search …; operator: LOW plugin/lib/sampo/train.py:8287 `sampo lane accept` on a queued lane with no LESSON line calls `_lands_drafts`, which calls `closewriter.write` (train.py:6344), a paid Haiku call that ca…; operator: LOW plugin/lib/sampo/lanes.py:6270 After a land, a builder stamp that never focused now blocks re-briefing for the whole FM_BRIEF_STALE_H window (6 h by default, lanes.py:6257) rather than …; operator: LOW plugin/lib/sampo/hooks.py:11106 On every builder stop, `subagent_report_stop` evaluates `_lane_task_id(pl)` eagerly as an argument, so a report that already names its task still does an…; operator: LOW plugin/README.md:5 The README's hook list still says subagent events only 'feed the ledger', but the new SubagentStopReport entry (hooks.json:274-287, no async, timeout 60) can block a …; operator: LOW MASTER.md:114 The new `fmclosewriter` file-map line links to docs/map/files-lib-1.md, but its only detailed entry is in docs/map/files-lib-6.md, so the link leads to a page that doesn't…; maintainer: MEDIUM plugin/tests/test_close_review_fixes.py:8 The file's 13 tests are module-level pytest-style functions that use bare assert and a monkeypatch fixture, but the project runner discove…; maintainer: MEDIUM plugin/lib/sampo/lanes.py:5347 The T-9029 clause that ends a stacked lane's walk at a commit whose subject names another task now returns a subject-derived line from the lane's new…; maintainer: LOW plugin/lib/sampo/hooks.py:10707 The condition 'if stored and not have:' sits in the else branch of 'if not stored:' (line 10698), so stored is always truthy there and the 'stored and'…; maintainer: LOW plugin/lib/sampo/hooks.py:10671 _BUILDER is documented as 'the one builder agent-type pattern', yet _close_fields builds a second agent-type regex from c.CLOSE_FIELD_AGENTS, so the tw…; maintainer: LOW plugin/lib/sampo/hooks.py:10655 _inside resolves both paths with realpath and re-implements the containment test that auditrun._within (auditrun.py:396) already provides, a near-dupli…
> DONE-WHEN: the lane is reviewed clean at a new tip, or its findings are fixed on it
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
- 2026-12-01T22:07:39Z created
## Follow-ups captured
