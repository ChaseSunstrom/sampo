---
id: T-10361
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-03T13:15:57Z
updated: 2026-12-03T18:45:29Z
asked: derived
---
# Lane pilot reviews files this lane never changed: the 13:16-13:19 verdicts at tip…
## Raw request
> lane pilot reviews files this lane never changed: the 13:16-13:19 verdicts at tip 4fd122b0f cite ANDON.md, cost.py, louhi.py, rune.py, test_cost.py (absent from git diff db29d0bb2..4fd122b0f, which touches 8 T-3935 files only), so changes-needed rounds chase other work and the lane waits for a person. Find which diff the pilot read (lanepilot.lane_diff / own_whole / fix_delta_base) and make the pilot read the lane's own change; lanepilot_verdicts.json entries and the resolve give-up hold the finding
> (a follow-up captured on T-3935)
## Interpretation
Reading 1 (chosen): the pilot's reviewers are briefed by `sampo audit prep` (cli.py, the `fork = merge-base HEAD branch` read, then diff fork..branch). The T-6303 fix (lanepilot.own_whole / trunk_base / fix_delta_base) only reaches the pilot's own whole diff (cache keys, local lens, sensitive scan) and the fix-delta path with a since commit; a first read, or a fix round after round 1 (scopes = ('', own), so no since), still takes the prep's HEAD-based fork, so when the main checkout's HEAD lags the trunk the lane merged in, trunk's files (other tasks' work) are briefed as the builder's change and the verdict cites them. Make the prep's no-since read use the lane's own change (tree of the trunk merge base to tip), the same as own_whole. Reading 2 (ruled out): lane_diff itself reads HEAD...tip and the pilot's verdict entries are keyed on it; the report names lane_diff, but lane_diff only feeds names/keys, and test_a_non_clean_lens_whole_diff_names_no_trunk_file_when_main_is_detached_behind_trunk already covers it. Reading 3 (ruled out): drop findings that cite files outside the diff; reviewers legitimately cite callers, so that would hide real findings.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane that merged trunk after main's HEAD fell behind it: `sampo audit prep` with no since briefs the lane's own files and not the trunk file, in the first read and after a fix round — verify with `python3 plugin/tests/run.py -p test_lanepilot.py -k first_prep_names_no_trunk_file`
- [ ] the test exists and the shared base helper has one definition used by own_whole and the prep — verify with `test "$(grep -c 'def test_the_first_prep_names_no_trunk_file' plugin/tests/test_lanepilot.py)" -ge 1 && grep -n 'own_base' plugin/lib/sampo/lanepilot.py plugin/lib/sampo/cli.py`
- [ ] the T-6303 suite for the fix delta and the whole diff stays green — verify with `python3 plugin/tests/run.py -p test_lanepilot.py -k DeltaExcludesTrunk`
## Non-goals
## Approach (options → choice → why)
Option 1: in cli.py audit prep, when the lane branch is live and no --base/since, take the base from lanepilot.trunk_base(p.root, tip) (merge base of the main checkout's branch and the tip) when it differs from merge-base(HEAD, branch), else keep the fork; likely outcome: the briefed diff holds only the lane's own files, one small change next to the existing T-6303 block, reuses trunk_base. Option 2: use-what-exists: call lanepilot.own_whole's base logic through one shared helper (extract `own_base(main, tip)` from own_whole, used by both own_whole and prep); likely outcome: one rule for both readers so they cannot drift again, a little more diff. Option 3: do-less: only log the base the prep used and wait for a recurrence; fails if the bug is as read, since every lane after a trunk merge with a lagging HEAD repeats the false rounds. Option 4: make the pilot pass --base to audit run; fails if auditrun/prep callers other than the pilot (builders' own reviews) still read the HEAD-based fork and the cache key (own) and the brief (fork) disagree again. Choice 2 (65%): one shared base helper, the prep and own_whole both read it, plus the prep's `upto` line names the base so the next odd verdict is diagnosable.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the red test first in plugin/tests/test_lanepilot.py DeltaExcludesTrunk (named test_the_first_prep_names_no_trunk_file_when_main_is_behind_trunk, plus one for a fix round with no since): lane forks, merges a trunk commit that main's HEAD lacks, commits its own file; prep_text('') must name the lane's file and not the trunk file; see it fail on the fork = merge-base HEAD branch read in cli.py audit prep  <- CURRENT
2. [ ] Extract one base helper (own_base) in lanepilot.py from own_whole and trunk_base, and use it in cli.py audit prep's no-since branch so the brief and the pilot's own_whole read the same change; keep the HEAD fork when they agree; name the base in the prep's upto line
3. [ ] Run the DeltaExcludesTrunk and wider lanepilot and audit prep tests, then sampo check --affected; log in the task how the 13:16 verdict for T-3935 arose (which read cited the extra files)
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py -p test_lanepilot.py -k first_prep_names_no_trunk_file` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 1.7s (0 jobs, 16 at a time; slowest: ; cpu 1.2 s) / NO TESTS RAN [ran] [world c30dcdb9a4] (2026-12-03T18:45:29Z)
- (ac 2) `test "$(grep -c 'def test_the_first_prep_names_no_trunk_file' plugin/tests/test_lanepilot.py)" -ge 1 && grep -n 'own_base' plugin/lib/sampo/lanepilot.py plugin/lib/sampo/cli.py` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-03T18:45:29Z)
## Log
- 2026-12-03T13:15:57Z created
## Follow-ups captured
