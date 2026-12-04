---
id: T-4075
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/tests/test_lane_land.py, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-09T14:49:50Z
updated: 2026-11-09T15:00:27Z
base: 0c9ebfa122e0629245847721696defb5dc5a979d
base_tree: 39e719aaba9e7b922367b553ef888fb0b7e30eb7
predict_minutes: 17
predict_attempts: 1
plan0_at: 2026-11-09T14:49:51Z
plan0_scope: []
verified: strong
---
# FIX: a close whose Close fields say 'CHANGELOG: none: <why>' writes that 'none: …' text into CHANGELOG.md as a bullet (T-4073's close, 2026-11-09), though 'none: <why>' means no line everywhere else (DOCS, Docs impact)
## Raw request
> FIX: a close whose Close fields say 'CHANGELOG: none: <why>' writes that 'none: …' text into CHANGELOG.md as a bullet (T-4073's close, 2026-11-09), though 'none: <why>' means no line everywhere else (DOCS, Docs impact)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a CHANGELOG field of none or 'none: why' adds no line and the close goes on; a real line still lands once — verify with `python3 plugin/tests/run.py test_close_fields`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: a close with CHANGELOG none: … leaves CHANGELOG.md as it was
2. [x] fix: _changelog_line skips a none value; drop T-4073's stray line
## Resume here
## Docs impact
none: _changelog_line's comment
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_land.CloseFields.test_a_changelog_field_of_none_adds_no_line` → ✗ exit 1 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: CloseFields 0s; cpu 1.2 s) / FAILED (1 classes: test_lane_land.CloseFields) [ran] [tree 488ca655f615] [world 3c28630d6b] (2026-11-09T14:50:10Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land.CloseFields` → exit 0 · Ran 0 tests in 2.6s (0 jobs, 16 at a time; slowest: ; cpu 1.4 s); 7 more green in the cache / OK [ran] [tree 8ab1ed594a52] [world 3c28630d6b] (2026-11-09T14:52:36Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land.CloseFields` → exit 0 · Ran 0 tests in 1.6s (0 jobs, 16 at a time; slowest: ; cpu 1.3 s); 7 more green in the cache / OK [ran] [tree 8ab1ed594a52] [world 3c28630d6b] (2026-11-09T14:52:39Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land.CloseFields` → exit 0 · Ran 0 tests in 2.1s (0 jobs, 16 at a time; slowest: ; cpu 1.3 s); 7 more green in the cache / OK [ran] [tree 8ab1ed594a52] [world 3c28630d6b] (2026-11-09T14:52:43Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land.CloseFields.test_a_changelog_field_of_none_adds_no_line` → exit 0 · Ran 0 tests in 1.7s (0 jobs, 16 at a time; slowest: ; cpu 1.3 s); 7 more green in the cache / OK [ran] [tree 8ab1ed594a52] [world 3c28630d6b] (2026-11-09T14:53:01Z)
- (ac 1) `python3 plugin/tests/run.py test_close_fields` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 16 at a time; slowest: ; cpu 1.3 s); 7 more green in the cache / OK [ran] [tree 8ab1ed594a52] [world 3c28630d6b] (2026-11-09T14:53:09Z)
- (audit edge) `self: read the diff: _changelog_line returns before writing when the CHANGELOG field starts with the word none (any case, 'none: why' or bare); any other value goes through close_line as before; T-4073's stray bullet is gone from CHANGELOG.md (the file equals HEAD)` → 'Nonetheless …' would not match (\bnone needs a word end: 'nonetheless' has none followed by t, so \b fails); an empty field writes nothing as before; the land's _close still demands a CHANGELOG field and reads its title from TITLE [tree 8ab1ed594a52] (2026-11-09T14:53:09Z)
- (audit self) `self: read the diff: _changelog_line returns before writing when the CHANGELOG field starts with the word none (any case, 'none: why' or bare); any other value goes through close_line as before; T-4073's stray bullet is gone from CHANGELOG.md (the file equals HEAD)` → no findings [tree 8ab1ed594a52] (2026-11-09T14:53:09Z)
## Log
- 2026-11-09T14:49:50Z created
- 2026-11-09T14:49:51Z focused
- 2026-11-09T14:49:51Z predicted from its closes: 17 min, 1 attempt(s)
- 2026-11-09T14:50:10Z set scope=['plugin/lib/sampo/cli.py', 'plugin/tests/test_lane_land.py', 'CHANGELOG.md']
- 2026-11-09T15:00:21Z done
- 2026-11-09T15:00:27Z committed 4bd6d659d (3 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2915 [FEATURE M, done, 4 steps] MASTER.md opens whole in one Read: each over-long section moves to docs/map shards, MASTER.md keeps a one-line-per-entry index with lin…
- T-2779 [CLEAN M, done, 5 steps] Hook notes and library messages say Sampo (T-2742 step 5a): every user-visible 'Foreman' string in plugin/lib/sampo/*.py, plugin/hooks/co…
- T-4054 [FIX S, done, 1 steps] FIX: sampo task finish closes a task whose brief has no CHANGELOG line in its Close… — lesson: when a later stage refuses on a missing inpu…
- decision 2026-10-30: [cites: the user's steer 2026-10-30 (third): fm find unused by sessions] [check: pending T-2184] Standing rule: a capability whose free arm beats th…
## Close fields
CHANGELOG: a close whose CHANGELOG field is none (or 'none: why') adds no CHANGELOG.md line, as DOCS and Docs impact already read it (T-4075)
TITLE: a CHANGELOG field of none adds no line (T-4075)
LESSON: one 'none: why' idiom across close fields: a field that skips it turns the reason into published text
NUMBERS: one stray bullet from T-4073's close (2026-11-09)
DOCS: none: _changelog_line's comment
## Measurements
one stray bullet from T-4073's close (2026-11-09)
## Why not caught
T-3500's tests only gave real CHANGELOG lines; 'none: why' was tested for DOCS and NUMBERS but never for CHANGELOG
## Lessons
- one 'none: why' idiom across close fields: a field that skips it turns the reason into published text
## Plan gaps
- failed first: step 1 red: a close with CHANGELOG none: … leaves CHANGELOG.md as it was
## Files touched
- plugin/tests/test_lane_land.py
- plugin/lib/sampo/cli.py
- CHANGELOG.md
