---
id: T-3974
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/models.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/smith.py, plugin/tests/test_smith_small.py, plugin/tests/test_models.py, plugin/tests/test_exam.py]
depends_on: []
source: discovered
created: 2026-11-08T18:28:13Z
updated: 2026-11-09T04:51:12Z
inferred_deps: [T-2878]
inferred_why: T-2878: named in its request
base: 980336296966bf312809873c05726cbf6c800dbe
base_tree: e133b6f89949ef844e47a8ef4d118929c846a57e
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-09T04:06:51Z
plan0_scope: [plugin/lib/sampo/models.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/smith.py, plugin/tests/test_smith_small.py, plugin/tests/test_models.py]
verified: strong
lane_stop: merged 2026-11-09T04:48:14Z
lane_verified: 4a395daf65b51763c2a335aa0234fff2077870f0
---
# Small-model mode: profile small key kept, exam grade and summary show the arm, --small journaled
## Raw request
> FIX: T-2878 review findings in the small-model mode: (1) models._profile drops a profile's "small" key, so smith.py:3257 and bench_swe.py:238 never enable small mode although cli help (cli.py ~8982) and site/pages.py advertise it: accept a boolean small in _profile, test it; (2) louhi.py writes the small marker (~4410) and the answer's small field (~4057) but the grade's tuple (~4680) and summary() never read them, nor the planner marker, so a --small and a plain arm of one model look identical: read them and show the arm; (3) --small isn't journaled and _load doesn't restore edited, so fm code --resume --small after a crash is refused as early done three times: journal it
## Interpretation
S, three verified findings of the T-2878 review: (1) models._profile (~262) builds the profile dict without a boolean small, so smith.py ~3257 'profile.get("small") is True' never fires: accept small as a boolean like ctx_variant; (2) louhi grade reads request, model, reason files (~4680) but not the small and planner markers that _run_agent writes (~4406, ~4410), and summary() (~4720) shows neither: read both and show 'small' and 'planner NAME'; (3) smith._journal_start (~3889) options lack small, and _load (~4182) restores options but not small or edited, so a resumed --small run is refused as early done: journal small in options and restore it (plus edited from journaled edit records).
## Assumptions (confidence)
## Acceptance criteria
- [x] a profile with small true keeps it, a non-boolean small is refused with a one-line reason — verify with `python3 plugin/tests/run.py test_models`
- [x] an exam grade row carries small and planner from the arm's markers and summary() shows them, so a small and a plain arm of one model differ — verify with `python3 plugin/tests/run.py test_exam`
- [x] a journal started with --small, loaded by _load, restores run.small, and an edited run restores edited — verify with `python3 plugin/tests/run.py test_smith_small`
## Non-goals
No change to what small mode does, to the CLI help text, or to the other exam arms.
## Approach (options → choice → why)
1) do less: only fix _profile. fails if: the exam rows still hide the arm and a resume still refuses. 2) use what exists: the ctx_variant boolean pattern in _profile, the request/model/reason marker loop in louhi grade, the options dict in smith._journal_start restored by _load. fails if: older journals lack small, handled by .get. Choice 2 (90%): three small edits, each beside its sibling.
## Risks and rollback
## Execution prompt
Files: plugin/lib/sampo/models.py (_profile), plugin/lib/sampo/louhi.py (grade marker loop ~4680, summary ~4720, the marker writes ~4406 and ~4410), plugin/lib/sampo/smith.py (_journal_start ~3889, _load ~4152). Write the three red tests first, one per finding, in test_models.py, test_louhi_models.py and test_smith_small.py. Copy each sibling pattern named above. Keep an old journal without small loading fine.
## Steps
1. [x] Red first: test_models.py (a profile dict with small true and one with small 'yes'), test_louhi_models.py (write the small and planner marker files in an answers dir, grade, assert the row and summary), test_smith_small.py (write a start record with options small true, call smith._load, assert run.small)
2. [x] plugin/lib/sampo/models.py _profile: if 'small' in d, require bool then p['small'] = d['small'] (copy the ctx_variant block); plugin/lib/sampo/louhi.py: add 'small' and 'planner' to the marker loop at ~4680 (small file holds 'on', store True) and show them in summary() beside reason
3. [x] plugin/lib/sampo/smith.py: _journal_start options gets small: run.small; _load sets run.small = run.small or opts.get('small'); set run.edited from the journal when an edit record is present (find where edits are logged ~937); run the three modules
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_models.Extras test_smith_small.Resume test_smith_small.SmallMode test_exam.ExamAuthors` → ✗ exit 1 · Ran 39 tests in 30.2s (19 jobs, 16 at a time; slowest: ExamAuthors.test_children_write_the_vague_ambiguous_and_missing_tool_requests 27s, ExamAuthors.test_children_author_slow_and_dep_scenarios_too 26 (start tree + this task's tests) [ran] [tree 4671e7f07144] [world 3c28630d6b] (2026-11-09T04:14:54Z)
- `python3 plugin/tests/run.py test_models.Extras test_smith_small.Resume test_smith_small.SmallMode test_exam.ExamAuthors` → exit 0 · Ran 1 tests in 4.0s (1 jobs, 16 at a time; slowest: Resume 0s; cpu 3.1 s); 38 more green in the cache / OK [ran] [tree 4671e7f07144] [world 3c28630d6b] (2026-11-09T04:14:54Z)
- (step 1) `python3 plugin/tests/run.py test_smith_small.Resume` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 16 at a time; slowest: ; cpu 1.6 s); 1 more green in the cache / OK [ran] [tree 4671e7f07144] [world 3c28630d6b] (2026-11-09T04:15:00Z)
- (step 2) `python3 plugin/tests/run.py test_models test_exam.ExamAuthors` → exit 0 · Ran 23 tests in 8.1s (7 jobs, 16 at a time; slowest: Bench 3s, RunRoute 1s, Profiles 0s; cpu 8.0 s); 94 more green in the cache / OK [ran] [tree 4671e7f07144] [world 3c28630d6b] (2026-11-09T04:15:09Z)
- (step 3) `python3 plugin/tests/run.py test_smith_small` → exit 0 · Ran 3 tests in 2.9s (1 jobs, 16 at a time; slowest: FixPlanCheck 0s; cpu 2.7 s); 19 more green in the cache / OK [ran] [tree 4671e7f07144] [world 3c28630d6b] (2026-11-09T04:15:12Z)
- (ac 1) `python3 plugin/tests/run.py test_models` → exit 0 · Ran 6 tests in 4.8s (5 jobs, 16 at a time; slowest: Bench 2s, RunRoute 1s, Models 0s; cpu 5.8 s); 95 more green in the cache / OK [ran] [tree 4671e7f07144] [world 3c28630d6b] (2026-11-09T04:16:16Z)
- (ac 2) `python3 plugin/tests/run.py test_exam` → exit 0 · Ran 35 tests in 29.1s (22 jobs, 16 at a time; slowest: ExamAuthors.test_children_write_the_vague_ambiguous_and_missing_tool_requests 26s, ExamAuthors.test_children_author_slow_and_dep_scenarios_too 26 [ran] [tree 4671e7f07144] [world 3c28630d6b] (2026-11-09T04:16:16Z)
- (ac 3) `python3 plugin/tests/run.py test_smith_small` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T04:15:12Z [ran] [tree 4671e7f07144] [world 3c28630d6b] (2026-11-09T04:16:16Z)
- (audit edge) `self: read the whole diff (3 library files, 21 lines): each fix copies its sibling; _profile keeps small like ctx_variant; grade reads planner and small beside model and reason and summary shows them; the journal start carries small and the first landed edit writes one edited record, both restored by _load` → an older journal without small or edited loads as before (the Resume test's second case); a small marker other than on reads as False; a profile without small has no small key, so smith's is-True check is unchanged [tree 4671e7f07144] (2026-11-09T04:16:16Z)
- (audit adversary) `self: read the whole diff (3 library files, 21 lines): each fix copies its sibling; _profile keeps small like ctx_variant; grade reads planner and small beside model and reason and summary shows them; the journal start carries small and the first landed edit writes one edited record, both restored by _load` → the edited record is written once per run, not per edit, so a long run's journal doesn't grow; a resume with --small given keeps it even if the journal says otherwise (or); grade's file stamps still override what the arguments said, as model did [tree 4671e7f07144] (2026-11-09T04:16:16Z)
- (audit self) `self: read the whole diff (3 library files, 21 lines): each fix copies its sibling; _profile keeps small like ctx_variant; grade reads planner and small beside model and reason and summary shows them; the journal start carries small and the first landed edit writes one edited record, both restored by _load` → no findings [tree 4671e7f07144] (2026-11-09T04:16:16Z)
## Log
- 2026-11-08T18:28:13Z created
- 2026-11-08T18:31:25Z planned from capture
- 2026-11-09T04:06:48Z lane: ~/.claude/foreman.lanes/T-3974 on foreman/T-3974
- 2026-11-09T04:06:51Z focused
- 2026-11-09T04:06:51Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-09T04:14:14Z set scope=['plugin/lib/sampo/models.py', 'plugin/lib/sampo/louhi.py', 'plugin/lib/sampo/smith.py', 'plugin/tests/test_smith_small.py', 'plugin/tests/test_models.py', 'plugin/tests/test_exam.py']
- 2026-11-09T04:14:14Z steer: the grade test lives in test_exam.py (its ExamAuthors case already grades a session arm end to end; test_louhi_models covers the classifier models, not the exam), so the scope takes test_exam.py and criterion 2 verifies there
- 2026-11-09T04:14:14Z criterion 2 verify: `python3 plugin/tests/run.py test_louhi_models` → `python3 plugin/tests/run.py test_exam`
- 2026-11-09T04:20:32Z done
- 2026-11-09T04:20:35Z committed 170e36f38 (7 files)
- 2026-11-09T04:48:14Z merged foreman/T-3974 in merge train
- 2026-11-09T04:48:16Z lane removed: ~/.claude/foreman.lanes/T-3974
- 2026-11-09T04:51:12Z verified: the full suite is green on ce048ca6f, which contains 4a395daf6
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-3707 [FIX L, done, 5 steps] Finish T-2742's plugin rename: the marketplace and plugin ids become sampo (sampo@sampo, sampo-ui@sampo, sampo-design@sampo) with a one-ste…
- research T-2878-taxonomy: Louhi's smith arm, `sampo exam run RUN --agent smith --model PROFILE --split all --limit 44`, on seeded exam runs of the
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
- similar past tasks were L: consider --tier L
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_core.py, plugin/tests/test_mint.py, plugin/tests/test_models.py, plugin/tests/test_moons_scale.py, plugin/tests/test_rename_scan.py, plugi…
## Close fields
CHANGELOG: Small-model mode works where it is advertised: a model profile's "small": true now turns it on (a non-boolean is refused by name), an exam row and line say "small" and name the planner, so a --small arm and a plain one of the same model read apart, and sampo code --resume of a --small run stays small and remembers an edit made before the crash, instead of refusing its finish as early done (T-3974).
## Why not caught
the T-2878 tests drove small mode only through --small on a fresh run; no test resumed one or set small in a profile
## Lessons
- a flag a run reads from its args must also go in the journal's start options, or a resume silently drops it
## Files touched
- plugin/lib/sampo/louhi.py
- plugin/lib/sampo/models.py
- plugin/lib/sampo/smith.py
- plugin/tests/test_exam.py
- plugin/tests/test_models.py
- plugin/tests/test_smith_small.py
