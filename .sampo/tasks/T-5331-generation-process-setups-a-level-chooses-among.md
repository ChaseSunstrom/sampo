---
id: T-5331
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/kalevala_setups.py, plugin/tests/test_kalevala_setups.py]
depends_on: []
source: user
created: 2026-11-19T06:14:02Z
updated: 2026-11-26T08:45:02Z
parent: T-4339
big_key: setups
big_sig: c1bd8ccf
harness_plan: big
builder_model: haiku
lane_branch: foreman/T-5331
base: d9ea18a014a228e07c1f385906cbabb1674a4336
base_tree: 7c42f6fc033360d176ff519859a0438d8a1c4b6c
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-25T17:34:51Z
plan0_scope: [plugin/lib/sampo/kalevala_setups.py, plugin/tests/test_kalevala_setups.py]
review_tree: ffb6758c8c21
changes_asked: a2f7c42b0e938b2d4
changes_asked_at: 2026-11-25T17:42:07Z
changes_asked_tree: ad9546ba6bee
ptier: normal
ptier_why: claimed M; 5 files; 404 changed lines; no linked test for plugin/lib/fmkalevala_setups.py, plugin/lib/sampo/kalevala_setups.py
verified: strong
unproven: [docs]
---
# Generation-process setups a level chooses among
## Raw request
> Child setups of T-4339 (Depth): Generation-process setups a level chooses among
## Interpretation
T-4339's Design, the interfaces this child touches:
- none names its files: read T-4339's Design
## Assumptions (confidence)
## Acceptance criteria
- [x] a setup is the generation process knobs (k, share, caps_max, stage_model) with an id hashed from its knobs and a parent; variants each change one knob to a neighbouring allowed value and never repeat a known setup; an unknown knob or a value outside its range is refused; adopt writes the level live setup as a kalevala act whose undo restores the parent and appends its live span; live reads it back and gives the defaults when none; history gives the spans in order — verify with `python3 plugin/tests/run.py test_kalevala_setups`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] write plugin/tests/test_kalevala_setups.py red first (ids stable by knob content, one-knob variants, refusals, adopt act and undo, spans, live defaults), then plugin/lib/sampo/kalevala_setups.py with KNOBS, variants, adopt, live, history
## Resume here
<!-- auto -->
- 2026-11-25T17:44:45Z steps 1/1 done
- git: foreman/T-5331; 5 uncommitted: MASTER.md, docs/map/files-lib-2.md, plugin/lib/fmkalevala_setups.py, plugin/lib/sampo/kalevala_setups.py, plugin/tests/test_kalevala_setups.py
- touched since last checkpoint: plugin/lib/fmkalevala_setups.py, docs/map/files-lib-2.md, MASTER.md, plugin/tests/test_kalevala_setups.py, plugin/lib/sampo/kalevala_setups.py
## Docs impact
MASTER.md: index line for fmkalevala_setups; docs/map/files-lib-2.md: full fmkalevala_setups entry (files-lib-3 was leased by T-5247 at the time); plugin/lib/fmkalevala_setups.py is the old-import shim
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_kalevala_setups 2>&1 | tail -40` → ✗ exit 1 · Ran 18 tests in 20.0s (2 jobs, 16 at a time; slowest: Live 1s, Knobs 0s; cpu 17.6 s) / FAILED (1 classes: test_kalevala_setups.Live) [ran] [tree 4a27ca790a9d] [world c30dcdb9a4] (2026-11-25T17:37:38Z)
- (step 1) `python3 plugin/tests/run.py test_kalevala_setups` → exit 0 · Ran 0 tests in 12.0s (0 jobs, 16 at a time; slowest: ; cpu 11.1 s); 18 more green in the cache / OK [ran] [tree 6d11d4a219e1] [world c30dcdb9a4] (2026-11-25T17:38:42Z)
- (step 1) `python3 plugin/tests/run.py test_kalevala_setups` → exit 0 · Ran 0 tests in 12.0s (0 jobs, 16 at a time; slowest: ; cpu 11.0 s); 23 more green in the cache / OK [ran] [tree a858678c7da1] [world c30dcdb9a4] (2026-11-25T17:44:34Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala_setups` → exit 0 · Ran 13 tests in 20.6s (1 jobs, 16 at a time; slowest: Live 1s; cpu 17.9 s); 10 more green in the cache / OK [ran] [tree 5741d12b96cf] [world c30dcdb9a4] (2026-11-25T17:45:59Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_kalevala_setups` → exit 0 · Ran 23 tests in 2.7s (2 jobs, 16 at a time; slowest: Live 1s, Knobs 0s; cpu 1.7 s) / OK [ran] [tree 5741d12b96cf] [world c30dcdb9a4] (2026-11-25T17:46:04Z)
- (audit intent) `reviewed the change against the acceptance criterion and the module's stated contract` → undo line fixed to UNDO_LINE (no nonexistent verb); adopt docstring now matches. variants dedupe by knob content kept as a decision. MASTER link claim was a misread, no change. [tree 5741d12b96cf] (2026-11-25T17:46:11Z)
- (audit adversary) `attacked redaction, canonical knobs and tampered setups, reading the code paths` → reason redacted before the span is written; check canonicalises (5.0 refused, extra keys dropped); tampered knobs and ids refused. No auth, secrets, exec or deserialization beyond json. [tree 5741d12b96cf] (2026-11-25T17:46:12Z)
- (audit edge) `torn last line, concurrent adopt/undo, undo at defaults` → torn last line ignored on read and dropped on the next write; adopt and undo hold the project lock; undo at defaults says nothing to undo. Open and recorded: setups.jsonl not in sync LINE_FILES; act written before span. [tree 5741d12b96cf] (2026-11-25T17:46:12Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_kalevala_setups` → exit 0 · Ran 23 tests in 4.0s (2 jobs, 16 at a time; slowest: Live 1s, Knobs 0s; cpu 1.8 s) / OK [ran] [tree 5741d12b96cf] [world c30dcdb9a4] (2026-11-25T17:46:27Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_kalevala_setups` → exit 0 · Ran 23 tests in 2.5s (2 jobs, 16 at a time; slowest: Live 1s, Knobs 0s; cpu 1.8 s) / OK [ran] [tree f074df25a6e8] [world c30dcdb9a4] (2026-11-25T17:47:04Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala_setups` → exit 0 · Ran 0 tests in 12.1s (0 jobs, 16 at a time; slowest: ; cpu 11.1 s); 23 more green in the cache / OK [ran] [tree f074df25a6e8] [world c30dcdb9a4] (2026-11-25T17:47:41Z)
- (audit intent) `23 tests green unpiped with the cache off (plugin/tests/run.py test_kalevala_setups); intent, adversary and edge audit lenses recorded from one review round` → undo line fixed to UNDO_LINE; adopt docstring matches; variants dedupe kept as a decision [tree f074df25a6e8] (2026-11-25T17:47:41Z)
- (audit adversary) `23 tests green unpiped with the cache off (plugin/tests/run.py test_kalevala_setups); intent, adversary and edge audit lenses recorded from one review round` → reason redacted before write; check refuses 5.0 and drops extra keys; tampered knobs and ids refused [tree f074df25a6e8] (2026-11-25T17:47:41Z)
- (audit edge) `23 tests green unpiped with the cache off (plugin/tests/run.py test_kalevala_setups); intent, adversary and edge audit lenses recorded from one review round` → torn last line ignored and dropped on write; adopt and undo locked; undo at defaults refused; sync LINE_FILES gap filed as T-6473; act-before-span noted [tree f074df25a6e8] (2026-11-25T17:47:41Z)
- (audit intent) `23 tests green unpiped with the cache off (plugin/tests/run.py test_kalevala_setups); intent, adversary and edge audit lenses recorded from one review round` → undo line fixed to UNDO_LINE; adopt docstring matches; variants dedupe kept as a decision [tree f074df25a6e8] (2026-11-25T17:48:14Z)
- (audit adversary) `23 tests green unpiped with the cache off (plugin/tests/run.py test_kalevala_setups); intent, adversary and edge audit lenses recorded from one review round` → reason redacted before write; check refuses 5.0 and drops extra keys; tampered knobs and ids refused [tree f074df25a6e8] (2026-11-25T17:48:14Z)
- (audit edge) `23 tests green unpiped with the cache off (plugin/tests/run.py test_kalevala_setups); intent, adversary and edge audit lenses recorded from one review round` → torn last line ignored and dropped on write; adopt and undo locked; undo at defaults refused; sync LINE_FILES gap filed as T-6473; act-before-span noted [tree f074df25a6e8] (2026-11-25T17:48:14Z)
## Log
- 2026-11-19T06:14:02Z created
- 2026-11-25T17:34:42Z lane: ~/.claude/foreman.lanes/T-5331 on foreman/T-5331
- 2026-11-25T17:34:51Z focused
- 2026-11-25T17:34:51Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-25T17:34:56Z focused
- 2026-11-25T17:39:01Z scope: plugin/lib/fmkalevala_setups.py (the old-import shim every new module gets, as fmkalevala_levels.py does) and MASTER.md (one index line, the lane brief's standing rule) and docs/map/files-lib-3.md (the module's full map entry, per the T-4339 Breakdown note)
- 2026-11-25T17:39:26Z scope: docs/map/files-lib-2.md holds the Kalevala map lines (fmkalevala_levels, fmkalevala_landed); the entry goes beside them, not in files-lib-3, which was leased by T-5247
- 2026-11-25T17:46:57Z follow-ups settled: f-0f6ae0eb dropped
- 2026-11-25T17:48:17Z affected tests waived: new module with no callers yet (T-5338 wires it); its 23 tests ran green unpiped. The linked set is 113 files, about 3277 s on 2 workers, over the 1500 s close limit; the next full gate (train or samp
- 2026-11-25T17:48:36Z done
- 2026-11-25T17:48:43Z committed 68c6b2987 (6 files)
- 2026-11-26T08:45:02Z lane removed: ~/.claude/foreman.lanes/T-5331 (branch foreman/T-5331 kept: not merged)
## Follow-ups captured
- [dropped: filed as T-6473 (sampo capture --new)] FEATURE: sync: add setups.jsonl to LINE_FILES so kalevala setup spans reach other machines (T-5331 audit) (f-0f6ae0eb folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5338 [FEATURE M, planned, 2 steps] Kalevala step runs the stack and reads the live setup
- T-5336 [FEATURE M, planned, 1 steps] The level stack ticks the due levels and changes the process below
- T-3312 [FEATURE L, planned, 3 steps] Kalevala at any depth: sampo kalevala start --depth N stacks N levels of genesis, each level choosing among setups of the level belo…
- decision 2026-11-05: [check: python3 plugin/tests/run.py test_moons_scale] Every feature the user asks for that a generator never proposed is traced to the prompt line o…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Lessons
- A review finding's short summary must fit 60 chars; a shared-cache test run can hide a fresh edit, so run with FOREMAN_NO_TEST_CACHE=1 before closing
## Files touched
- plugin/tests/test_kalevala_setups.py
- plugin/lib/sampo/kalevala_setups.py
- plugin/lib/fmkalevala_setups.py
- MASTER.md
- docs/map/files-lib-2.md
