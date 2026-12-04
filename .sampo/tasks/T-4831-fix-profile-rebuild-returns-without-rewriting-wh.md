---
id: T-4831
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-16T21:33:56Z
updated: 2026-11-16T22:25:25Z
base: 6436753ffbad5a5391c0c8b88fffbe1f2315cc9e
base_tree: 751ae8873730988475131bae830e165c52d44da5
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-16T21:43:11Z
plan0_scope: []
verified: strong
unproven: [docs]
---
# FIX: profile.rebuild() returns without rewriting when build() is empty (no seed, no…
## Raw request
> FIX: profile.rebuild() returns without rewriting when build() is empty (no seed, no memories), so an older profile.md and its linked AGENTS.md/GEMINI.md keep a private term added later; on an empty build remove or scrub the old profile and unlink its copies (T-4819's builder, 2026-11-16)
## Interpretation
profile.rebuild() returns early when build() is empty (no seed, no memories), so an older profile.md and the block it put in a linked AGENTS.md or GEMINI.md stay, holding whatever they held, a private term added since included. Reading 1: an empty build means there is no profile: remove profile.md and Sampo's block from each linked tool's rules file, keeping the user's own text and the link opt-in, so a later build links again. Chosen. Reading 2: scrub the old profile in place; ruled out: it keeps lines from memories that are gone.
## Assumptions (confidence)
## Acceptance criteria
- [x] an empty build removes the old profile.md and Sampo's block from each linked rules file, keeps the user's own text there and the link opt-in, and a later build links again — verify with `python3 plugin/tests/run.py test_profile -k empty_build`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Failing test: an empty build after a linked one
2. [x] rebuild removes the profile and clears each linked block on an empty build
## Resume here
<!-- auto -->
- 2026-11-16T21:43:31Z step 1/2: Failing test: an empty build after a linked one
- git: foreman/build; 0 uncommitted
## Docs impact
docs/map/files-lib-3.md (the links line)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_profile -k empty_build` → ✗ exit 1 · Ran 1 tests in 0.8s (1 jobs, 8 at a time; slowest: Profile 0s; cpu 0.7 s) / FAILED (1 classes: test_profile.Profile) [ran] [tree 5c88a21ca762] [world c30dcdb9a4] (2026-11-16T21:43:34Z)
- (step 1) `python3 plugin/tests/run.py test_profile -k empty_build` → ✗ exit 1 · Ran 1 tests in 0.8s (1 jobs, 8 at a time; slowest: Profile 0s; cpu 0.7 s) / FAILED (1 classes: test_profile.Profile) [ran] [tree 2950b0d2cb55] [world c30dcdb9a4] (2026-11-16T21:43:43Z)
- (step 2) `python3 plugin/tests/run.py test_profile test_private_terms` → exit 0 · Ran 47 tests in 8.9s (21 jobs, 8 at a time; slowest: Unreadable.test_a_new_reader_of_the_list_must_be_classified 4s, Profile 3s, Stories 2s; cpu 13.8 s); 40 more green in the cache / OK [ran] [tree 0235e63d3e4a] [world c30dcdb9a4] (2026-11-16T21:44:05Z)
- `python3 plugin/tests/run.py test_profile -k empty_build` → ✗ exit 1 · Ran 1 tests in 2.9s (1 jobs, 8 at a time; slowest: Profile 0s; cpu 2.8 s) / FAILED (1 classes: test_profile.Profile) (start tree + this task's tests) [ran] [tree 0099f576b294] [world c30dcdb9a4] (2026-11-16T21:44:38Z)
- `python3 plugin/tests/run.py test_profile -k empty_build` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 8 at a time; slowest: Profile 0s; cpu 0.6 s) / OK [ran] [tree 0099f576b294] [world c30dcdb9a4] (2026-11-16T21:44:38Z)
- (ac 1) `python3 plugin/tests/run.py test_profile -k empty_build` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T21:44:38Z [ran] [tree 0099f576b294] [world c30dcdb9a4] (2026-11-16T21:45:00Z)
- (audit edge) `self: read the diff as an adversary: _clear runs only after build() returned no text, which never happens under an unreadable private-term list (scrub raises first, so T-4804's withheld profile is kept); it writes only the rules path link() writes, removes only Sampo's marked block via agents._block, skips a missing file, and keeps links.json, so a second run is a no-op and a later build relinks (tested)` → no seed and no memories with a linked codex file → profile.md gone, AGENTS.md back to the user's own text, profile show says no profile; seed restored → linked again (test_an_empty_build_removes_the_old_profile_and_its_linked_block) [tree 0099f576b294] (2026-11-16T21:45:00Z)
- (audit adversary) `self: read the diff as an adversary: _clear runs only after build() returned no text, which never happens under an unreadable private-term list (scrub raises first, so T-4804's withheld profile is kept); it writes only the rules path link() writes, removes only Sampo's marked block via agents._block, skips a missing file, and keeps links.json, so a second run is a no-op and a later build relinks (tested)` → a rebuild under a damaged private-term list raises before _clear, so the profile is withheld, never wiped (test_the_profile_is_withheld_not_cleared_when_the_list_is_unreadable still green) [tree 0099f576b294] (2026-11-16T21:45:00Z)
- (audit self) `self: read the diff as an adversary: _clear runs only after build() returned no text, which never happens under an unreadable private-term list (scrub raises first, so T-4804's withheld profile is kept); it writes only the rules path link() writes, removes only Sampo's marked block via agents._block, skips a missing file, and keeps links.json, so a second run is a no-op and a later build relinks (tested)` → no findings [tree 0099f576b294] (2026-11-16T21:45:00Z)
- (audit edge) `self: read the diff as an adversary: _clear runs only after build() returned no text, which never happens under an unreadable private-term list (scrub raises first, so T-4804's withheld profile is kept); it writes only the rules path link() writes, removes only Sampo's marked block via agents._block, skips a missing file, and keeps links.json, so a second run is a no-op and a later build relinks (tested)` → no seed and no memories with a linked codex file → profile.md gone, AGENTS.md back to the user's own text, profile show says no profile; seed restored → linked again (test_an_empty_build_removes_the_old_profile_and_its_linked_block) [tree 0099f576b294] (2026-11-16T21:57:25Z)
- (audit adversary) `self: read the diff as an adversary: _clear runs only after build() returned no text, which never happens under an unreadable private-term list (scrub raises first, so T-4804's withheld profile is kept); it writes only the rules path link() writes, removes only Sampo's marked block via agents._block, skips a missing file, and keeps links.json, so a second run is a no-op and a later build relinks (tested)` → a rebuild under a damaged private-term list raises before _clear, so the profile is withheld, never wiped (test_the_profile_is_withheld_not_cleared_when_the_list_is_unreadable still green) [tree 0099f576b294] (2026-11-16T21:57:25Z)
- (audit self) `self: read the diff as an adversary: _clear runs only after build() returned no text, which never happens under an unreadable private-term list (scrub raises first, so T-4804's withheld profile is kept); it writes only the rules path link() writes, removes only Sampo's marked block via agents._block, skips a missing file, and keeps links.json, so a second run is a no-op and a later build relinks (tested)` → no findings [tree 0099f576b294] (2026-11-16T21:57:25Z)
- (audit edge) `self: read the diff as an adversary: _clear runs only after build() returned no text, which never happens under an unreadable private-term list (scrub raises first, so T-4804's withheld profile is kept); it writes only the rules path link() writes, removes only Sampo's marked block via agents._block, skips a missing file, and keeps links.json, so a second run is a no-op and a later build relinks (tested); train 1116j's gate passed on the tree holding it` → no seed and no memories with a linked codex file → profile.md gone, AGENTS.md back to the user's own text, profile show says no profile; seed restored → linked again (test_an_empty_build_removes_the_old_profile_and_its_linked_block) [tree 73489a67cae0] (2026-11-16T22:25:18Z)
- (audit adversary) `self: read the diff as an adversary: _clear runs only after build() returned no text, which never happens under an unreadable private-term list (scrub raises first, so T-4804's withheld profile is kept); it writes only the rules path link() writes, removes only Sampo's marked block via agents._block, skips a missing file, and keeps links.json, so a second run is a no-op and a later build relinks (tested); train 1116j's gate passed on the tree holding it` → a rebuild under a damaged private-term list raises before _clear, so the profile is withheld, never wiped (test_the_profile_is_withheld_not_cleared_when_the_list_is_unreadable still green) [tree 73489a67cae0] (2026-11-16T22:25:18Z)
- (audit self) `self: read the diff as an adversary: _clear runs only after build() returned no text, which never happens under an unreadable private-term list (scrub raises first, so T-4804's withheld profile is kept); it writes only the rules path link() writes, removes only Sampo's marked block via agents._block, skips a missing file, and keeps links.json, so a second run is a no-op and a later build relinks (tested); train 1116j's gate passed on the tree holding it` → no findings [tree 73489a67cae0] (2026-11-16T22:25:18Z)
## Log
- 2026-11-16T21:33:56Z created
- 2026-11-16T21:43:08Z set tier=S
- 2026-11-16T21:43:09Z planned: it has criteria and steps
- 2026-11-16T21:43:11Z focused
- 2026-11-16T21:43:11Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-16T22:05:22Z committed by hand: the finish's linked-test set (half the suite, profile.py is a hub) timed out; the next train's full gate covers this tree, then the finish reuses it
- 2026-11-16T22:25:25Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4819 [SECURITY S, active, 2 steps] FIX: sampo private add does not rebuild or relink the profile, so a new private term…
- T-4785 [SECURITY M, done, 1 steps] Sampo check rm is not guarded against a builder session in a lane (fmguard.py:8132… — lesson: Every path that moves a trunk must call …
- T-4783 [SECURITY M, done, 1 steps] The multi-id merge train does not run the private-term check (T-3999) that the… — lesson: a runner that never raises turns a failure i…
- decision 2026-11-07: T-3574: mirror file names holding the user's GitHub handle (T-2811, T-2846) are left as they are
- similar past tasks were M: consider --tier M
- similar finished tasks took 1–1 steps
## Lessons
- a derived file whose sources went empty is removed with its copies, not left as it was: an early return on empty keeps whatever the old copy held
## Plan gaps
- failed first: step 1 Failing test: an empty build after a linked one
## Files touched
- plugin/tests/test_profile.py
- plugin/lib/sampo/profile.py
- docs/map/files-lib-3.md
