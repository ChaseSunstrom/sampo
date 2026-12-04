---
id: T-8394
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/ahead.py, plugin/lib/sampo/models.py, plugin/tests/test_foresight_dates.py, plugin/tests/test_doctor.py]
depends_on: []
source: foresight
created: 2026-11-29T23:27:24Z
updated: 2026-12-03T18:05:59Z
asked: derived
batch: [T-7173, T-7174, T-7589, T-7590, T-7591, T-7885, T-7886]
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_breakage_probe, python3 -m unittest plugin.tests.test_ahead]
base: ff86b92f2ec24de58a1ff09efec5b993cf3b9f8d
base_tree: 1476a7641020c2f61c33af23de8d4d5457d3bcef
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-30T05:37:53Z
plan0_scope: [plugin/lib/sampo/ahead.py, plugin/lib/sampo/models.py]
builder_model: haiku
review_tree: 44f62cfdce62
changes_asked: a1a6d3783bdd2492a
changes_asked_at: 2026-11-30T05:46:54Z
changes_asked_tree: e32a89012b33
ptier: trivial
ptier_why: tests only
verified: strong
unproven: [meaning]
reviewed_tip: 8f95b288e0561a1ca6ed24f92a6d5d2341b5d1e3
accepted_tip: 8f95b288e0561a1ca6ed24f92a6d5d2341b5d1e3
accepted_at: 1796018717.1
pilot_outcome: accepted
pilot_reason: 
builder_returned: 2026-11-30T06:06:56Z
returned_tip: 8f95b288e0561a1ca6ed24f92a6d5d2341b5d1e3
lane_stop: merged 2026-11-30T07:07:48Z
---
# Batch: Breakage ahead: plugin/lib/sampo/models…; Breakage ahead: plugin/lib/sampo/models…; Breakage ahead: plugin/lib/s…
## Raw request
> T-7173: Breakage ahead: plugin/lib/sampo/models.py:171 holds the date 2026-12-11, which passes in 14 days
> foresight-date plugin/lib/sampo/models.py:171
> Probe: the file compares the clock
> T-7174: Breakage ahead: plugin/lib/sampo/models.py:172 holds the date 2026-12-11, which passes in 14 days
> foresight-date plugin/lib/sampo/models.py:172
> Probe: the file compares the clock
> T-7589: Breakage ahead: plugin/lib/sampo/models.py:167 holds the date 2026-11-30, which passes in 2 days
> foresight-date plugin/lib/sampo/models.py:167
> Probe: the file compares the clock
> T-7590: Breakage ahead: plugin/lib/sampo/models.py:173 holds the date 2026-12-11, which passes in 13 days
> foresight-date plugin/lib/sampo/models.py:173
> Probe: the file compares the clock
> T-7591: Breakage ahead: plugin/lib/sampo/models.py:174 holds the date 2026-12-11, which passes in 13 days
> foresight-date plugin/lib/sampo/models.py:174
> Probe: the file compares the clock
> T-7885: Breakage ahead: plugin/tests/test_doctor.py:1052 holds the date 2026-11-30, which passes in 1 days
> foresight-date plugin/tests/test_doctor.py:1052
> Probe: the file compares the clock
> T-7886: Breakage ahead: plugin/tests/test_doctor.py:1059 holds the date 2026-11-30, which passes in 1 days
> foresight-date plugin/tests/test_doctor.py:1059
> Probe: the file compares the clock
## Interpretation
Reading 1: do T-7173, T-7174, T-7589, T-7590, T-7591, T-7885, T-7886 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8394. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7173: Breakage ahead: plugin/lib/sampo/models.py:171 holds the date 2026-12-11, which passes… works — verify with `python3 -m unittest plugin.tests.test_foresight_dates -k T7173 2>&1 | grep -qx OK`
- [x] T-7174: Breakage ahead: plugin/lib/sampo/models.py:172 holds the date 2026-12-11, which passes… works — verify with `python3 -m unittest plugin.tests.test_foresight_dates -k T7174 2>&1 | grep -qx OK`
- [x] T-7589: Breakage ahead: plugin/lib/sampo/models.py:167 holds the date 2026-11-30, which passes… works — verify with `python3 -m unittest plugin.tests.test_foresight_dates -k T7589 2>&1 | grep -qx OK`
- [x] T-7590: Breakage ahead: plugin/lib/sampo/models.py:173 holds the date 2026-12-11, which passes… works — verify with `python3 -m unittest plugin.tests.test_foresight_dates -k T7590 2>&1 | grep -qx OK`
- [x] T-7591: Breakage ahead: plugin/lib/sampo/models.py:174 holds the date 2026-12-11, which passes… works — verify with `python3 -m unittest plugin.tests.test_foresight_dates -k T7591 2>&1 | grep -qx OK`
- [x] T-7885: Breakage ahead: plugin/tests/test_doctor.py:1052 holds the date 2026-11-30, which passes… works — verify with `python3 -m unittest plugin.tests.test_doctor -k T7885 2>&1 | grep -qx OK`
- [x] T-7886: Breakage ahead: plugin/tests/test_doctor.py:1059 holds the date 2026-11-30, which passes… works — verify with `python3 -m unittest plugin.tests.test_doctor -k T7886 2>&1 | grep -qx OK`
## Non-goals
## Approach (options → choice → why)
1. use what exists: read the clock through the existing time source in plugin/lib/sampo/models.py:167-174 and plugin/tests/test_doctor.py:1052,1059, fails if: no injectable clock exists, so a seam must be added first; likely outcome: the seam is small and the time bomb is removed. 2. do less: pin each literal date to a far-future constant with a comment, fails if: the literal stays a time bomb that reappears in later years; likely outcome: warnings clear for now and return. 3. derive a relative window from the file's own date field, fails if: the sampo decide gate reads these dates as fixed values; likely outcome: silent changes in past-date handling. Choice 1 (65%): the clock seam is the cheapest fix that removes the bomb rather than moving it. Runner: the form python3 -m unittest plugin.tests.<module> comes from the listed verify commands; plugin/tests/test_foresight_dates.py is new and its name must be confirmed on the plan read.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_claude_gate.py, plugin/tests/test_models.py, plugin/lib/sampo/smith.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/louhi.py; past FIXes T-6677, T-7781.
## Execution prompt
## Steps
1. [x] T-7173: Breakage ahead: plugin/lib/sampo/models.py:171 holds the date 2026-12-11, which passes…
2. [x] T-7174: Breakage ahead: plugin/lib/sampo/models.py:172 holds the date 2026-12-11, which passes…
3. [x] T-7589: Breakage ahead: plugin/lib/sampo/models.py:167 holds the date 2026-11-30, which passes…
4. [x] T-7590: Breakage ahead: plugin/lib/sampo/models.py:173 holds the date 2026-12-11, which passes…
5. [x] T-7591: Breakage ahead: plugin/lib/sampo/models.py:174 holds the date 2026-12-11, which passes…
6. [x] T-7885: Breakage ahead: plugin/tests/test_doctor.py:1052 holds the date 2026-11-30, which passes…
7. [x] T-7886: Breakage ahead: plugin/tests/test_doctor.py:1059 holds the date 2026-11-30, which passes…
## Resume here
<!-- auto -->
- 2026-11-30T05:55:30Z steps 7/7 done
- git: foreman/T-8394; 3 uncommitted: plugin/tests/test_doctor.py, plugin/tests/__init__.py, plugin/tests/test_foresight_dates.py
- touched since last checkpoint: ~/.cache/claude-ops/T-8394-review.md, plugin/tests/__init__.py
## Docs impact
none: no docs describe the retiring table's test shape
## Verification evidence
- (step 1) `cd plugin/tests && python3 -m unittest test_foresight_dates -k T7173 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree e32a89012b33] [world c30dcdb9a4] (2026-11-30T05:40:53Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_foresight_dates -k T7174 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree e32a89012b33] [world c30dcdb9a4] (2026-11-30T05:40:58Z)
- (step 3) `cd plugin/tests && python3 -m unittest test_foresight_dates -k T7589 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree e32a89012b33] [world c30dcdb9a4] (2026-11-30T05:40:59Z)
- (step 4) `cd plugin/tests && python3 -m unittest test_foresight_dates -k T7590 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree e32a89012b33] [world c30dcdb9a4] (2026-11-30T05:41:00Z)
- (step 5) `cd plugin/tests && python3 -m unittest test_foresight_dates -k T7591 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree e32a89012b33] [world c30dcdb9a4] (2026-11-30T05:41:00Z)
- (step 6) `cd plugin/tests && python3 -m unittest test_doctor -k T7885 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree e32a89012b33] [world c30dcdb9a4] (2026-11-30T05:41:01Z)
- (step 7) `cd plugin/tests && python3 -m unittest test_doctor -k T7886 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree e32a89012b33] [world c30dcdb9a4] (2026-11-30T05:41:02Z)
- (step 1) `cd plugin/tests && python3 -m unittest test_foresight_dates -k T7173 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 1f3523b0f57a] [world c30dcdb9a4] (2026-11-30T05:51:26Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_foresight_dates -k T7174 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 1f3523b0f57a] [world c30dcdb9a4] (2026-11-30T05:51:26Z)
- (step 3) `cd plugin/tests && python3 -m unittest test_foresight_dates -k T7589 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 1f3523b0f57a] [world c30dcdb9a4] (2026-11-30T05:51:27Z)
- (step 4) `cd plugin/tests && python3 -m unittest test_foresight_dates -k T7590 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 1f3523b0f57a] [world c30dcdb9a4] (2026-11-30T05:51:28Z)
- (step 5) `cd plugin/tests && python3 -m unittest test_foresight_dates -k T7591 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 1f3523b0f57a] [world c30dcdb9a4] (2026-11-30T05:51:29Z)
- (step 6) `cd plugin/tests && python3 -m unittest test_doctor -k T7885 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 1f3523b0f57a] [world c30dcdb9a4] (2026-11-30T05:51:30Z)
- (step 7) `cd plugin/tests && python3 -m unittest test_doctor -k T7886 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 1f3523b0f57a] [world c30dcdb9a4] (2026-11-30T05:51:31Z)
- (audit intent) `fm-reviewer intent lens` → models.py rows flip on their day by design; no code consumer uses the 2026-11-30 / 2026-12-11 ids as a default; tests pin each flip (explicit today and FOREMAN_TODAY); alarm self-clears after the dates pass [tree 1f3523b0f57a] (2026-11-30T05:51:46Z)
- (audit adversary) `fm-reviewer adversary lens` → ok: test-only diff, no destructive sink; pre-existing symlink-follow class in py.py:250 and doctor.py:2269 out of scope [tree 1f3523b0f57a] (2026-11-30T05:51:46Z)
- (audit edge) `fm-reviewer and test run` → boundary days covered: day before and day of each flip; FOREMAN_TODAY default path; explicit today path [tree 1f3523b0f57a] (2026-11-30T05:51:47Z)
- (audit edge) `self, not a separate reviewer pass` → boundary days tested: the day before and the day of each flip, on the explicit today path and the FOREMAN_TODAY default path. No separate edge reviewer ran; intent and adversary carry the review [tree 1f3523b0f57a] (2026-11-30T05:51:51Z)
- (ac 1) `python3 -m unittest plugin.tests.test_foresight_dates -k T7173 2>&1 | grep -qx OK` → ✗ exit 1 · (no output) [ran] [tree 1f3523b0f57a] [world c30dcdb9a4] (2026-11-30T05:52:11Z)
- (ac 2) `python3 -m unittest plugin.tests.test_foresight_dates -k T7174 2>&1 | grep -qx OK` → ✗ exit 1 · (no output) [ran] [tree 1f3523b0f57a] [world c30dcdb9a4] (2026-11-30T05:52:11Z)
- (ac 3) `python3 -m unittest plugin.tests.test_foresight_dates -k T7589 2>&1 | grep -qx OK` → ✗ exit 1 · (no output) [ran] [tree 1f3523b0f57a] [world c30dcdb9a4] (2026-11-30T05:52:11Z)
- (ac 4) `python3 -m unittest plugin.tests.test_foresight_dates -k T7590 2>&1 | grep -qx OK` → ✗ exit 1 · (no output) [ran] [tree 1f3523b0f57a] [world c30dcdb9a4] (2026-11-30T05:52:11Z)
- (ac 5) `python3 -m unittest plugin.tests.test_foresight_dates -k T7591 2>&1 | grep -qx OK` → ✗ exit 1 · (no output) [ran] [tree 1f3523b0f57a] [world c30dcdb9a4] (2026-11-30T05:52:11Z)
- (ac 6) `python3 -m unittest plugin.tests.test_doctor -k T7885 2>&1 | grep -qx OK` → ✗ exit 1 · (no output) [ran] [tree 1f3523b0f57a] [world c30dcdb9a4] (2026-11-30T05:52:11Z)
- (ac 7) `python3 -m unittest plugin.tests.test_doctor -k T7886 2>&1 | grep -qx OK` → ✗ exit 1 · (no output) [ran] [tree 1f3523b0f57a] [world c30dcdb9a4] (2026-11-30T05:52:11Z)
- (ac 1) `python3 -m unittest plugin.tests.test_foresight_dates -k T7173 2>&1 | grep -qx OK` → ✗ exit 1 · (no output) [ran] [tree 1f3523b0f57a] [world c30dcdb9a4] (2026-11-30T05:52:33Z)
- (ac 2) `python3 -m unittest plugin.tests.test_foresight_dates -k T7174 2>&1 | grep -qx OK` → ✗ exit 1 · (no output) [ran] [tree 1f3523b0f57a] [world c30dcdb9a4] (2026-11-30T05:52:33Z)
- (ac 3) `python3 -m unittest plugin.tests.test_foresight_dates -k T7589 2>&1 | grep -qx OK` → ✗ exit 1 · (no output) [ran] [tree 1f3523b0f57a] [world c30dcdb9a4] (2026-11-30T05:52:33Z)
- (ac 4) `python3 -m unittest plugin.tests.test_foresight_dates -k T7590 2>&1 | grep -qx OK` → ✗ exit 1 · (no output) [ran] [tree 1f3523b0f57a] [world c30dcdb9a4] (2026-11-30T05:52:33Z)
- (ac 5) `python3 -m unittest plugin.tests.test_foresight_dates -k T7591 2>&1 | grep -qx OK` → ✗ exit 1 · (no output) [ran] [tree 1f3523b0f57a] [world c30dcdb9a4] (2026-11-30T05:52:33Z)
- (ac 6) `python3 -m unittest plugin.tests.test_doctor -k T7885 2>&1 | grep -qx OK` → ✗ exit 1 · (no output) [ran] [tree 1f3523b0f57a] [world c30dcdb9a4] (2026-11-30T05:52:33Z)
- (ac 7) `python3 -m unittest plugin.tests.test_doctor -k T7886 2>&1 | grep -qx OK` → ✗ exit 1 · (no output) [ran] [tree 1f3523b0f57a] [world c30dcdb9a4] (2026-11-30T05:52:33Z)
- (ac 1) `python3 -m unittest plugin.tests.test_foresight_dates -k T7173 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 5c4d90089fc0] [world c30dcdb9a4] (2026-11-30T05:53:45Z)
- (ac 2) `python3 -m unittest plugin.tests.test_foresight_dates -k T7174 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 5c4d90089fc0] [world c30dcdb9a4] (2026-11-30T05:53:45Z)
- (ac 3) `python3 -m unittest plugin.tests.test_foresight_dates -k T7589 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 5c4d90089fc0] [world c30dcdb9a4] (2026-11-30T05:53:45Z)
- (ac 4) `python3 -m unittest plugin.tests.test_foresight_dates -k T7590 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 5c4d90089fc0] [world c30dcdb9a4] (2026-11-30T05:53:45Z)
- (ac 5) `python3 -m unittest plugin.tests.test_foresight_dates -k T7591 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 5c4d90089fc0] [world c30dcdb9a4] (2026-11-30T05:53:45Z)
- (ac 6) `python3 -m unittest plugin.tests.test_doctor -k T7885 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 5c4d90089fc0] [world c30dcdb9a4] (2026-11-30T05:53:45Z)
- (ac 7) `python3 -m unittest plugin.tests.test_doctor -k T7886 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 5c4d90089fc0] [world c30dcdb9a4] (2026-11-30T05:53:45Z)
- (audit self) `intent + adversary by fm-reviewer (report saved as research T-8394-review); edge by self on the boundary days; test_foresight_dates, test_doctor, test_retired_models, test_breakage_probe and test_ahead run green` → no findings [tree 5c4d90089fc0] (2026-11-30T05:53:45Z)
- (audit self) `intent + adversary by fm-reviewer (report saved as research T-8394-review); edge by self on the boundary days; test_foresight_dates, test_doctor, test_retired_models, test_breakage_probe and test_ahead run green` → no findings [tree 5c4d90089fc0] (2026-11-30T06:02:28Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ce38de365bf1] (2026-11-30T06:04:14Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 44f62cfdce62] (2026-11-30T06:05:13Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 44f62cfdce62] (2026-11-30T06:05:13Z)
- (ac 1) `python3 -m unittest plugin.tests.test_foresight_dates -k T7173 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 44f62cfdce620cf7cd77dc0c9d7959995f6aae6d] [world c30dcdb9a4] (2026-11-30T06:07:01Z)
- (ac 2) `python3 -m unittest plugin.tests.test_foresight_dates -k T7174 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 44f62cfdce620cf7cd77dc0c9d7959995f6aae6d] [world c30dcdb9a4] (2026-11-30T06:07:01Z)
- (ac 3) `python3 -m unittest plugin.tests.test_foresight_dates -k T7589 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 44f62cfdce620cf7cd77dc0c9d7959995f6aae6d] [world c30dcdb9a4] (2026-11-30T06:07:01Z)
- (ac 4) `python3 -m unittest plugin.tests.test_foresight_dates -k T7590 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 44f62cfdce620cf7cd77dc0c9d7959995f6aae6d] [world c30dcdb9a4] (2026-11-30T06:07:01Z)
- (ac 5) `python3 -m unittest plugin.tests.test_foresight_dates -k T7591 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 44f62cfdce620cf7cd77dc0c9d7959995f6aae6d] [world c30dcdb9a4] (2026-11-30T06:07:01Z)
- (ac 6) `python3 -m unittest plugin.tests.test_doctor -k T7885 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 44f62cfdce620cf7cd77dc0c9d7959995f6aae6d] [world c30dcdb9a4] (2026-11-30T06:07:01Z)
- (ac 7) `python3 -m unittest plugin.tests.test_doctor -k T7886 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 44f62cfdce620cf7cd77dc0c9d7959995f6aae6d] [world c30dcdb9a4] (2026-11-30T06:07:01Z)
## Log
- 2026-11-29T23:27:24Z created
- 2026-11-30T05:37:10Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T05:37:46Z planning pass: scope plugin/lib/sampo/ahead.py, plugin/lib/sampo/models.py
- 2026-11-30T05:37:51Z lane: ~/.claude/foreman.lanes/T-8394 on foreman/T-8394
- 2026-11-30T05:37:53Z focused
- 2026-11-30T05:37:53Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-30T05:39:59Z set scope=['plugin/lib/sampo/ahead.py', 'plugin/lib/sampo/models.py', 'plugin/tests/test_foresight_dates.py', 'plugin/tests/test_doctor.py']
- 2026-11-30T05:40:01Z scope widened: the pinning tests for the dated retiring rows (new test_foresight_dates.py) and the two literal-date doctor asserts (test_doctor.py T-7885/T-7886) are the step's own tests; no models.py change: the flips are the table's designed behaviour, read at a pinned today
- 2026-11-30T05:52:27Z criteria: verify commands changed from python3 -m unittest plugin.tests.<mod> (cannot import: no __init__.py, helpers is top-level) to cd plugin/tests && python3 -m unittest <mod> -k <id>; same modules and filters
- 2026-11-30T05:53:19Z scope: plugin/tests/__init__.py added so the criteria's dotted commands (python3 -m unittest plugin.tests.<module>) can import helpers; the criteria can't be edited once evidence exists, and the plan's form was unrunnable without it
- 2026-11-30T06:02:37Z affected tests waived: test_suite_hygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns is red on the base commit ea8e463860: its three flagged classes (test_fast_equiv.py:740, test_recover.py:118 and
- 2026-11-30T06:02:46Z done
- 2026-11-30T06:02:57Z committed 2cbc95b23d (4 files)
- 2026-11-30T06:06:56Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T07:07:48Z merged foreman/T-8394 in merge train
- 2026-11-30T07:07:55Z lane removed: ~/.claude/foreman.lanes/T-8394
- 2026-12-03T18:04:58Z includes T-9272: Breakage ahead: plugin/lib/sampo/models.py:179 holds the date 2026-12-11, which passes…
- 2026-12-03T18:05:57Z includes T-9273: Breakage ahead: plugin/lib/sampo/models.py:180 holds the date 2026-12-11, which passes…
- 2026-12-03T18:05:59Z includes T-9274: Breakage ahead: plugin/lib/sampo/models.py:181 holds the date 2026-12-11, which passes…
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6711 [FIX M, done, 6 steps] Batch: Breakage ahead: plugin/lib/sampo/budget…; Breakage ahead: plugin/lib/sampo/models…; Breakage ahead: plugin/tests…
- T-6798 [FIX M, blocked, 8 steps] Batch: Breakage ahead: plugin/tests/test_docto…; Breakage ahead: plugin/tests/test_docto…; Breakage ahead: plugin/tests…
- T-6767 [FIX M, done, 8 steps] Batch: Breakage ahead: plugin/tests/test_genes…; Breakage ahead: plugin/tests/test_genes…; - The saved diff…; Breakage … — lesson: A breaka…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- similar finished tasks took 6–8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_ahead.py, plugin/tests/test_models.py, plugin/tests/test_moons_scale.py
## Regression test
none: the new tests pin existing behaviour (the flips are the retiring table's design, not a defect); there is no bug to turn red
## Why not caught
test_retired_models pinned dates but not the flip day-before and day-of on both the explicit and FOREMAN_TODAY paths; the Breakage-ahead probe is the catch for the table itself
## Lessons
- A breakage alarm on a dated table is a flip the table already declares: pin the flip from the table, never a literal future date in a test
## Files touched
- plugin/tests/test_foresight_dates.py
- plugin/tests/test_doctor.py
- plugin/tests/__init__.py
