---
id: T-9175
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/foldcheck.py, plugin/lib/sampo/concerns.py, plugin/tests/test_cli.py, plugin/tests/test_lanes.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_selfcheck.py, plugin/lib/sampo/lanepilot.py]
depends_on: []
source: discovered
created: 2026-12-01T00:45:33Z
updated: 2026-12-01T00:45:33Z
asked: derived
deferred_from: T-8309
inferred_deps: [T-8309]
inferred_why: T-8309: named in its request
---
# Review findings left on T-8309 after its fix rounds
## Raw request
> The lane pilot accepted T-8309 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - edge: MEDIUM plugin/lib/sampo/train.py:6658 With no run record inside the window (empty or missing runs dir, corrupt records, or records older than SAMPO_KNOWN_RED_MIN, default 60 min), run.py prints {} with exit 0, _known_red_check returns {} rather than None, and clear_fixed_parks treats 'no word'
> - edge: MEDIUM plugin/lib/sampo/train.py:5870 The T-7841 blocked check runs once when a train's ids are cut (train.py:5870), but the train merges through _merge_in (train.py:1153-1174), which never checks status, and lanes.merge (lanes.py:9191), which carries the only status check, is not on the train
> - edge: LOW plugin/lib/sampo/train.py:6662 clear_fixed_parks decides from a snapshot brief (train.py:6641-6659) but its clear closure (6662-6666) runs on the fresh brief inside cli.mutate with no re-check, so a park another session sets between the snapshot and the mutate is erased and that lane is ju
> - intent: MEDIUM plugin/lib/sampo/cli.py:14485 T-8074 is not fixed by this diff: the only fix-round change to this area removed the dead no_hint clause, and the OutcomeError exclusion on this line was already in the base (shown as context in the hunk; the only addition is a comment at cli.py:14484). l
> - intent: LOW plugin/tests/test_cli.py:2340 The T-7354 ask was to make the LeadSequences fold test red on the base commit, but the new 'new with plan and focus flags' test uses --interpretation and --focus, which already exist on base (cli.py:11551 and cli.py:11557, unchanged by the diff), so it passe
> - intent: LOW plugin/tests/test_lanepilot.py:541 The T-6367 ask says the stubbed lens run in the PilotHaiku tests must record the lenses the close requires, but the diff does not touch PilotHaiku or its stubs, and the decision log says no code change was made; the acceptance check is only that the ver
> - intent: LOW plugin/lib/sampo/cli.py:11592 A new user-visible option, task set --log NOTE, was added that the request did not name (the request asked for a fold verb to be made red first); it is in neither the changelog nor the acceptance criteria.
> - intent: LOW CHANGELOG.md:13 The changelog entry names only the blocked-lane wait and park clearing; the landed-ask line (T-7739), the ANDON.md commit guard (T-8143), the named skipped --first ids (T-7881) and the new set --log option are not mentioned, so a user reading the changelog would not learn
> - adversary: MEDIUM plugin/lib/sampo/lanes.py:9107 hide_andon only sets skip-worktree and never unstages, so an ANDON.md already staged in the lane's index (a builder's `git add ANDON.md` left uncommitted) still gets committed by the next `add -A` and `commit`, both in the fix commit (lanepilot.py:173
> - adversary: MEDIUM plugin/lib/sampo/train.py:5870 The blocked check runs once before train(), and nothing in _run re-reads status before _fast_forward (train.py:3444, gate up to 1800 s at train.py:2903), so a task blocked while its train's gate runs still merges into trunk; the lanes.py:9194 check co
> - adversary: LOW plugin/tests/run.py:1291 The T-7881 fix covers only window 0 (run.py:1281-1284); with a window above 0 and no run record inside it, run.py prints {} with exit 0 (records older than the window are skipped at run.py:1661 and 1669), _known_red_check returns {} (train.py:6614), so train.p
> - operator: MEDIUM plugin/lib/sampo/train.py:6658 A park for a class still red on trunk is cleared once trunk's red run record is older than SAMPO_KNOWN_RED_MIN (default 60 min, run.py:1617-1628), because known_red returns {} with exit 0 when no record falls in the window (run.py:1669-1676), and _know
> - operator: LOW plugin/lib/sampo/train.py:6610 With SAMPO_KNOWN_RED_MIN=0 in the environment, run.py --known-red exits 3 (run.py:1281-1284), _known_red_check returns None, and clear_fixed_parks silently clears nothing: no message is printed, so a user who turned known-red reordering off also loses the
> - operator: LOW CHANGELOG.md:13 The one new CHANGELOG bullet covers only lane merges and park clears; the user-visible changes for fm task set --log (cli.py:1033 and the parser at cli.py:11592), the lane land --first 'not trained, still parked' lines and new JSON keys skipped and cleared (train.py:701
> - maintainer: MEDIUM plugin/lib/sampo/cli.py:14484 The T-8074 'fix' is comment-only: the guard on the next line (`and not isinstance(e, OutcomeError)`, cli.py:14485) is unchanged base code shown as context in src.diff, and the comment-only edit at lanepilot.py:2993 likewise changes no behaviour, so Ex
> - maintainer: LOW plugin/lib/sampo/train.py:6663 clear() hard-codes the five stop keys ('lane_stop', 'lane_stop_tip', 'postmerge_red', 'postmerge_sha', 'postmerge_at'), which duplicates c.NEW_LANE_CLEARS (core.py:9573) that lanes.py:1135 and 9856 already use, so a key added to the shared tuple would n
> - maintainer: LOW plugin/lib/sampo/train.py:5781 `if cleared := clear_fixed_parks(p, main):` binds `cleared` in _land_trains, and no later line in that function reads it (the only other `cleared` reads are in cmd_land at train.py:7008 and 7014, which use their own variable), so the name is dead.
> - maintainer: LOW plugin/lib/sampo/train.py:5871 The message says 'blocked since the land began: not merged' for every id whose status is 'dropped' or 'blocked', so a task dropped during a land is reported as blocked.
> - maintainer: LOW plugin/tests/test_lanes.py:13158 AndonMd.test_a_lane_made_before_the_guard_still_hides_its_tracked_note_at_commit calls slanes.hide_andon(lane) itself and then runs plain git add/commit, so it never reaches _commit_fix or the hide_andon call sites in lanes.py; its comment 'the commit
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
- 2026-12-01T00:45:33Z created
## Follow-ups captured
