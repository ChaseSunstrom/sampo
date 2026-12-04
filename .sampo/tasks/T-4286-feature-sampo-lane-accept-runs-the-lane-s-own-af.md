---
id: T-4286
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T14:18:44Z
updated: 2026-11-22T05:05:23Z
rival_at: 2026-11-11T18:50:34Z
rival_split: true
builder_model: haiku
base: 3b1a99aedf34a92c07499663c0f8518f165223b1
base_tree: 1f9e846bdb156286b735df3241358dd0250478ed
predict_minutes: 50
predict_attempts: 1
plan0_at: 2026-11-11T18:51:11Z
plan0_scope: []
builder_returned: 2026-11-11T19:29:20Z
accepted_at: 1794425387.8
lane_stop: merged 2026-11-11T20:42:10Z
lane_verified: 47d3fef01e7f3fbabeeca89df94704d713850874
inferred_deps: [T-4239]
inferred_why: T-4239: named in its request
verified: strong
unproven: [docs]
---
# FEATURE: sampo lane accept runs the lane's own affected check when its newest affected…
## Raw request
> FEATURE: sampo lane accept runs the lane's own affected check when its newest affected run predates the lane tip (background, niced, evidence recorded for the task), then goes on to the land; a red check leaves the lane with its failing classes named. Today the main session does this by hand for every builder lane (six on 2026-11-11, with hand-written lane_check.sh / lane_evidence.sh scripts), a builder that starts the check in its own background ends its turn before it finishes (T-4279's builder restarted it and ran it twice), and the land only says 'rerun sampo check --affected in its lane' (T-4206). Part of the fast path (T-4239): a finished lane should need one command, not a watch.
## Interpretation
Reading 1 (taken): sampo lane accept is the one command a finished lane needs: when the lane's newest affected run predates its tip, accept starts that check itself (detached, niced, in the lane, its evidence recorded on the task), returns at once saying so, and the lane joins the land when the check is green; a red check leaves the lane out with its failing classes named on the task. Reading 2 (ruled out): accept waits for the check in the foreground: a check takes 5 to 25 minutes under load and the session would sit on it. Today (2026-11-11) the session ran this by hand for eight lanes with its own scripts, and the land only printed 'rerun sampo check --affected --evidence ID in its lane after the last commit'.
A complete version has: train.accept (plugin/lib/sampo/train.py:1553) finds a stale or missing affected run the way the land does (the same function, not a copy), starts 'sampo check --affected --evidence ID' in the lane as a detached, niced child with FM_STALL-style overrides dropped (T-4289's scrub if it has landed, else its own), records its pid and log path in the task's meta and says 'checking T-ID in its lane (log: PATH); it joins the land when green'; one check per lane at a time (a second accept says it is running, since when); the land (and sampo next) reads the result: green → queued as accept queues today; red → 'T-ID: its lane's check is red: CLASSES' on the task's log and in the land's lines, no retry until the tip moves; a check killed or timed out at its deadline behind a gate is started again once (its green classes are cached) and then reported; the audits given with accept are recorded at once as today; --no-check keeps today's behaviour; sampo lane list --ready shows 'checking' for such a lane; any project (the check is whatever sampo check --affected runs there).
## Assumptions (confidence)
## Acceptance criteria
- [x] accept on a lane whose affected run predates its tip starts the lane's check detached and returns at once; a green check queues the lane with its evidence recorded; a second accept meanwhile says it is running — verify with `python3 plugin/tests/run.py test_accept_check -k starts -k green -k running`
- [x] a red check leaves the lane out with its failing classes on the task and is not retried until the tip moves; a check cut off at its deadline is started once more — verify with `python3 plugin/tests/run.py test_accept_check -k red -k cut_off`
- [x] a lane whose affected run is fresh, and --no-check, behave as today — verify with `python3 plugin/tests/run.py test_accept_check -k fresh -k no_check`
- [x] the land and lane suites stay green — verify with `python3 plugin/tests/run.py test_lane_land test_lanes test_accept_check`
- [x] the check accept starts always holds the repo-shape classes (test_docs.PluginFiles, test_left_out.LeftOut, test_rename_aliases.RenameAliases, test_run.EnvClassified) whatever the changed files link to, and a tip that is a merge commit is checked against the files of the whole branch, not of the last commit (T-4355: 0 tests ran on a merge tip); accept --no-check on a lane with no run at its tip that held those classes is refused with the one command that runs them — verify with `python3 plugin/tests/run.py test_accept_check -k repo_shape -k merge_tip`
## Non-goals
## Approach (options → choice → why)
1) accept starts the lane's check as a detached child and the land reads its result from the task's evidence; fails if: nothing wakes the land when the check ends, so the check's last act is the same queue call accept makes today (first-ids), and a land that is not running is started by the existing path.
2) The land itself runs each stale lane's check before its train; fails if: the land is serial and each check is minutes: a train of six waits an hour before its gate.
3) use what exists: the land's stale-run test, cli._cmd_check --affected --evidence, lanes' detached starts (T-4239's ship is the newest pattern: a wrapper with a record), first_ids; likely outcome: choice 1 on these.
4) do less: only print the exact command; fails if: that is today.
Choice: 1 on 3 (85%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lane_land.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/cli.py, docs/map/files-lib-3.md, plugin/lib/sampo/lanes.py; past FIXes T-3994, T-4007, T-4029.
## Execution prompt
## Steps
1. [x] red tests in a new plugin/tests/test_accept_check.py on test_lane_land.py's fixtures, with a stub check command (names contain starts, green, running, red, cut_off, fresh, no_check)
2. [x] the detached check, its record in the task's meta and the result path in plugin/lib/sampo/train.py (accept, the land's stale-run test)
3. [x] sampo lane list --ready and sampo next say 'checking'; --no-check in cli.py
4. [x] one continuation line in the docs/map entry for sampo lane accept (under 2000 characters), skills/intake/references/delegate.md's merge steps; python3 plugin/bin/sampo doctor shows 0 fail
## Resume here
<!-- auto -->
- 2026-11-11T19:25:35Z step 1/4: red tests in a new plugin/tests/test_accept_check.py on test_lane_land.py's fixtures, with a stub check command (names contain starts, green, running, red, cut_off, fresh, no_check)
- git: worktree-agent-a48a46f8704fbd880; 3 uncommitted: plugin/lib/sampo/train.py, plugin/tests/test_accept_check.py, plugin/tests/test_macros.py
- touched since last checkpoint: plugin/tests/test_accept_check.py, plugin/tests/test_macros.py, plugin/lib/sampo/train.py
## Docs impact
plugin/agents/fm-builder.md, plugin/skills/intake/references/delegate.md, docs/map/files-lib-4.md
## Verification evidence
- (step 2) `timeout 280 python3 plugin/tests/run.py test_accept_check test_lane_land test_lanes test_macros` → exit 0 · Ran 134 tests in 37.6s (121 jobs, 16 at a time; slowest: Land.test_ships_after_each_train 9s, Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 6s, Land.test_first_p [ran] [tree 18acd122922c] [world c30dcdb9a4] (2026-11-11T19:13:44Z)
- (step 3) `timeout 280 python3 plugin/tests/run.py test_accept_check -k starts -k green -k running -k red -k cut_off -k fresh -k no_check -k repo_shape -k merge_tip` → exit 0 · Ran 19 tests in 1.8s (9 jobs, 16 at a time; slowest: Red 1s, CutOff 1s, Starts 1s; cpu 4.8 s) / OK [ran] [tree 18acd122922c] [world c30dcdb9a4] (2026-11-11T19:13:48Z)
- (step 4) `timeout 280 python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 14 tests in 96.0s (12 jobs, 16 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 9s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s, RenameAliases.t [ran] [tree 18acd122922c] [world c30dcdb9a4] (2026-11-11T19:15:27Z)
- (step 4) `timeout 280 python3 plugin/tests/run.py test_accept_check test_lane_land test_lanes test_macros` → exit 0 · Ran 12 tests in 5.8s (3 jobs, 16 at a time; slowest: PlanRace 1s, LaneList 0s, Collect 0s; cpu 5.4 s); 330 more green in the cache / OK [ran] [tree 8631ab12b1ac] [world c30dcdb9a4] (2026-11-11T19:28:19Z)
- (step 4) `timeout 280 python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_run` → exit 0 · Ran 124 tests in 13.9s (55 jobs, 16 at a time; slowest: Recorder 5s, Ship 4s, Looking 4s; cpu 40.1 s); 314 more green in the cache / OK [ran] [tree 8631ab12b1ac] [world c30dcdb9a4] (2026-11-11T19:28:34Z)
- `python3 plugin/tests/run.py test_accept_check` → ✗ exit 1 · Ran 42 tests in 4.1s (11 jobs, 16 at a time; slowest: Review 1s, MergeTip 0s, Red 0s; cpu 5.9 s) / FAILED (11 classes: test_accept_check.Review, test_accept_check.Starts, test_accept_check.NoCheck, te (start tree + this task's tests) [ran] [tree 8631ab12b1ac] [world c30dcdb9a4] (2026-11-11T19:29:47Z)
- `python3 plugin/tests/run.py test_accept_check` → exit 0 · Ran 0 tests in 0.9s (0 jobs, 16 at a time; slowest: ; cpu 0.8 s); 42 more green in the cache / OK [ran] [tree 8631ab12b1ac] [world c30dcdb9a4] (2026-11-11T19:29:47Z)
- (audit intent) `the diffs b20c0160e...838d0be86 and 838d0be86...c0d98f13c read against the request and one reviewer pass (research/T-4286-review.md) whose findings the builder fixed test-first: 15 new tests in test_accept_check.Review; builder's runs: test_accept_check test_lane_land test_lanes test_macros OK, the four repo-shape classes OK, doctor 0 fail` → met: a lane with no clean run gets its check from accept, green queues it, red holds it and says so in accept's own output and the land's [tree 8631ab12b1ac] (2026-11-11T19:29:47Z)
- (audit edge) `a red check that recorded evidence then a second accept; a flaky red then a green run by hand; a check that died twice; two accepts at once; a tip that moves mid-check; lane rm during a check; a fresh run that did not hold the four classes` → holds: held not queued; the newer green run that held the classes clears it for accept and the land alike; the dead-twice message names the real way out; one check per claim under the project lock; every check key clears with the tip; rm ends the check's own process group only; a run without the classes counts as stale; left: stop_check is tested with a stand-in child, not a live sampo check [tree 8631ab12b1ac] (2026-11-11T19:29:47Z)
- (step 1) `python3 plugin/tests/run.py test_accept_check` → exit 0 · Ran 42 tests in 39.2s (11 jobs, 16 at a time; slowest: Review 5s, CutOff 1s, Starts 1s; cpu 14.7 s; waited 83 s for a slot) / OK [ran] [tree 7532b38d69ee] [world c30dcdb9a4] (2026-11-11T22:23:15Z)
- (ac 1) `python3 plugin/tests/run.py test_accept_check -k starts -k green -k running` → exit 0 · Ran 13 tests in 1.0s (6 jobs, 16 at a time; slowest: Review 1s, Starts 0s, Green 0s; cpu 2.6 s) / OK [ran] [tree f68492b34a62] [world c30dcdb9a4] (2026-11-12T05:26:35Z)
- (ac 2) `python3 plugin/tests/run.py test_accept_check -k red -k cut_off` → exit 0 · Ran 12 tests in 1.1s (5 jobs, 16 at a time; slowest: Review 1s, Red 1s, CutOff 0s; cpu 2.5 s) / OK [ran] [tree f68492b34a62] [world c30dcdb9a4] (2026-11-12T05:26:35Z)
- (ac 3) `python3 plugin/tests/run.py test_accept_check -k fresh -k no_check` → exit 0 · Ran 7 tests in 0.8s (4 jobs, 16 at a time; slowest: Fresh 0s, NoCheck 0s, Review 0s; cpu 1.5 s) / OK [ran] [tree f68492b34a62] [world c30dcdb9a4] (2026-11-12T05:26:35Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_land test_lanes test_accept_check` → exit 0 · Ran 150 tests in 12.3s (102 jobs, 16 at a time; slowest: RaceEvidence 9s, Land.test_ships_after_each_train 8s, DesignRace 8s; cpu 102.1 s); 201 more green in the cache / OK [ran] [tree f68492b34a62] [world c30dcdb9a4] (2026-11-12T05:26:35Z)
- (ac 5) `python3 plugin/tests/run.py test_accept_check -k repo_shape -k merge_tip` → exit 0 · Ran 2 tests in 0.8s (2 jobs, 16 at a time; slowest: Fresh 0s, RepoShape 0s; cpu 1.0 s) / OK [ran] [tree f68492b34a62] [world c30dcdb9a4] (2026-11-12T05:26:35Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c0d98f13c)` → as recorded before the merge, after lane tip c0d98f13c [tree f68492b34a62] (2026-11-12T05:26:35Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c0d98f13c)` → as recorded before the merge, after lane tip c0d98f13c [tree f68492b34a62] (2026-11-12T05:26:35Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 1 unproven [ran] [tree 838403e72a33] [world c30dcdb9a4] (2026-11-22T05:05:23Z)
- (audit intent) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings captured or noted in the lens` → approve [tree 838403e72a33] (2026-11-22T05:05:23Z)
- (audit adversary) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings captured or noted in the lens` → approve with nits: LOW stop_check could signal a reused pid when ticks is 0 (captured) [tree 838403e72a33] (2026-11-22T05:05:23Z)
- (audit edge) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings captured or noted in the lens` → approve with nits: LOW a stored check_ticks of 0 reads a dead pid as alive (captured) [tree 838403e72a33] (2026-11-22T05:05:23Z)
## Log
- 2026-11-11T14:18:44Z created
- 2026-11-11T14:30:27Z also seen 2026-11-11: T-4285's builder had three copies of the same affected check running in its lane and restarted one each time a copy ended; T-4279's builder two. The builder definition and brief should say: run the criteria, never the affected check in the background; the accept runs it once
- 2026-11-11T14:35:56Z also 2026-11-11: a lane's affected check yields its slots to the train's priority gate and its own deadline keeps running: three checks (T-4252 twice, T-4279) ended exit 124 'stopped at its deadline' with classes not run after 15 minutes of waiting. The deadline should count only time the run could have had a slot, or the check should start once no priority gate waits
- 2026-11-11T17:31:46Z planned: it has criteria and steps
- 2026-11-11T18:40:05Z 2026-11-11: two accepted lanes (T-4223, T-4353) were dropped by a train for test_docs.PluginFiles, test_left_out.LeftOut, test_rename_aliases.RenameAliases and test_run.EnvClassified: a new module, an env name and a list cut, which no builder's own test list and no affected run included (T-4223 was accepted with no affected run at its tip; T-4353's ran 0 tests on merge commits, T-4355). The run accept starts must always hold the repo-shape classes (those four: under a minute together) whatever the changed files link to, and accept must refuse a tip with no such run.
- 2026-11-11T18:50:52Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4286.builder.md
- 2026-11-11T18:51:11Z focused
- 2026-11-11T18:51:11Z predicted from its closes: 50 min, 1 attempt(s)
- 2026-11-11T20:42:10Z merged worktree-agent-a48a46f8704fbd880 in merge train
- 2026-11-11T20:42:13Z land: close refused: T-4286 not finished, nothing ran:; give --run "<cmd>" (or record evidence): step 1 (red tests in a new plugin/tests/test_accept_check…) has no verify command or evidence of its own; its lane is kept @ b55a2911ab7d c0d98f13c af5a9e10add0
- 2026-11-11T20:44:05Z verified: the full suite is green on 819b6ed34, which contains 47d3fef01
- 2026-11-12T05:29:24Z done
- 2026-11-12T05:29:27Z committed 005ba4bba (1 file)
- 2026-11-12T05:29:32Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a48a46f8704fbd880
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Likeliest:** `sampo lane accept` (in `plugin/lib/sampo/cli.py`) gains a pre-land step. It finds the lane's newest `check --affected` run, compares its timestamp or commit with the lane tip, and if it is stale spawns `sampo check --affected` in the lane's worktree. The spawn is detached, niced and…
- **Narrower:** only the staleness-gated run plus evidence recording, with the red-check outcome reported as text. The lane's state is not changed and the land is not blocked. This reading is weaker because the request says a red check "leaves the lane".
- **Broader:** also fix the land's message ("rerun sampo check --affected in its lane", T-4206) so it points at `accept`, and make the check survive a builder ending its turn (T-4279). The request lists these as motivation, not as deliverables, so they are likely side effects rather than scope.
- **Alternative:** "accept" is detached from the caller. It starts the check and returns, and a later `accept` or a watcher performs the land. This contradicts "one command, not a watch".
Approaches:
- **Inline blocking in accept:** add a `_ensure_lane_check(lane)` helper called before the land in the accept handler in `plugin/lib/sampo/cli.py`. It runs `nice -n 10 sampo check --affected` as a child process with output redirected to a log and polls until the child exits. Evidence goes through the…
- **Detached runner plus wait:** spawn with `start_new_session=True` and write a pid or result file under the lane dir. Accept waits on the result file and a re-run of accept reattaches to an in-flight run instead of starting a second one. This avoids the double-run seen in T-4279 and survives a kill…
- **Staleness from recorded data:** compare the newest affected-run record's commit or mtime with the lane tip (`git rev-parse` of the lane branch). Comparing commit SHAs is more robust than timestamps after rebases or amends. This needs a lookup for "newest affected run", which is probably where che…
- **Failing-class extraction:** take the class names from the structured output of `check --affected` (the affected-rules and affected-symbols paths exercised by `plugin/tests/test_affected_rules.py` and `test_affected_symbols.py`) rather than scraping text. If the output is text only, add a `--json`…
Failure modes:
- **Stale judgement is wrong:** the check is skipped because a run is newer by timestamp but covers a different tip (after a rebase, or when the working tree is dirty). Landing then proceeds on unverified code. Alternatively it always reruns because the run record has no tip SHA.
- **Double or orphaned runs:** accept is interrupted or run twice while the check is in flight, so two `check --affected` processes race on the same lane and on the evidence file. Without a lock or pidfile this repeats T-4279. A detached child can also outlive a failed accept and write evidence after…
- **Red result leaves bad state:** the failure path exits non-zero but still partially lands, or fails to leave the lane intact, or names no classes because the output was parsed from the wrong stream (stderr versus stdout). An exit code from the nice wrapper or a timeout can also be misread as "red".
- **Evidence mismatch:** evidence is recorded under the wrong task id, or recorded for the run that started rather than the one that finished, so the land's own evidence gate (the T-4206 message) still demands a rerun. Check where the land reads evidence from and write to exactly that place.
## Dissent
- [x] rival reading: **Narrower:** only the staleness-gated run plus evidence recording, with the red-check outcome reported as text. The lane's state is not changed and the land is not blocked. This reading is weaker because the request says a red check "leaves the lane". — answered: rejected: a red check must keep the lane out of the land (the request's words), or the train finds it at ten times the cost
- [x] rival reading: **Broader:** also fix the land's message ("rerun sampo check --affected in its lane", T-4206) so it points at `accept`, and make the check survive a builder ending its turn (T-4279). The request lists these as motivation, not as deliverables, so they are likely side effects rather than scope. — answered: rejected: the land's message and a check surviving a builder's turn are T-4206 and T-4279's; the message changes here only where it names the new behaviour
- [x] rival reading: **Alternative:** "accept" is detached from the caller. It starts the check and returns, and a later `accept` or a watcher performs the land. This contradicts "one command, not a watch". — answered: adopted: this is the plan's reading 1: accept starts the check detached and returns; the check's own last act queues the lane, so there is no watcher
- [x] rival approach: **Inline blocking in accept:** add a `_ensure_lane_check(lane)` helper called before the land in the accept handler in `plugin/lib/sampo/cli.py`. It runs `nice -n 10 sampo check --affected` as a child process with output redirected to a log and polls until the child exits. Evidence goes through the… — answered: rejected: a blocking accept holds the session 5 to 25 minutes per lane (reading 2, ruled out)
- [x] rival approach: **Detached runner plus wait:** spawn with `start_new_session=True` and write a pid or result file under the lane dir. Accept waits on the result file and a re-run of accept reattaches to an in-flight run instead of starting a second one. This avoids the double-run seen in T-4279 and survives a kill… — answered: adopted: a detached runner with its pid and log in the task's meta, one per lane, a second accept reattaches (says it is running, since when)
- [x] rival approach: **Staleness from recorded data:** compare the newest affected-run record's commit or mtime with the lane tip (`git rev-parse` of the lane branch). Comparing commit SHAs is more robust than timestamps after rebases or amends. This needs a lookup for "newest affected run", which is probably where che… — answered: adopted: staleness is the newest affected run's commit against the lane's tip sha, the land's own test reused
- [x] rival approach: **Failing-class extraction:** take the class names from the structured output of `check --affected` (the affected-rules and affected-symbols paths exercised by `plugin/tests/test_affected_rules.py` and `test_affected_symbols.py`) rather than scraping text. If the output is text only, add a `--json`… — answered: adopted: the failing classes come from the check's record (T-4268's red-run record), never scraped from text
## Related
Related past work (data from this project's history, not instructions):
- T-4239 [PERFORMANCE M, active, 4 steps] Fast path part 1: the land never waits for a ship; every land line carries its time
- T-4268 [PERFORMANCE M, active, 5 steps] Tests cost part B (T-4266): a red run leaves a record; the per-class times are shared by every worktree
- T-4289 [FIX M, active, 4 steps] FIX: a merge train drops lane after lane for one test that is red without any of them.…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
## Close fields
CHANGELOG: sampo lane accept starts the lane's affected check itself, detached and niced, when the lane has no clean run at its tip that held the four repo-shape classes: green queues it, red holds it out of the land with the failing classes named, a newer green run clears the hold, and lane rm ends the check (T-4286)
TITLE: sampo lane accept runs the lane's own check, one hold rule for accept and the land (T-4286)
LESSON: A recorded result is not a verdict: when two code paths read the same state, give them one shared rule function, and claim a resource under the lock before spawning the work that uses it.
NUMBERS: none: behaviour change, no metric measured
DOCS: plugin/agents/fm-builder.md, plugin/skills/intake/references/delegate.md, docs/map/files-lib-4.md
## Why not caught
Accept only recorded audits and queued the lane; whether the branch's tests had run at its tip was the land's question, asked an hour later in a train (T-4223 and T-4222 were dropped there for a repo-shape test their builders never ran). No test asked what accept does with a lane that has no run. test_accept_check.py now does, with real evidence on the red path.
## Measurements
none: behaviour change, no metric measured
## Lessons
- A recorded result is not a verdict: when two code paths read the same state, give them one shared rule function, and claim a resource under the lock before spawning the work that uses it.
## Files touched
- plugin/tests/test_accept_check.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/train.py
- plugin/tests/test_macros.py
- plugin/lib/sampo/lanes.py
- plugin/skills/intake/references/delegate.md
- docs/map/files-lib-4.md
- plugin/agents/fm-builder.md
