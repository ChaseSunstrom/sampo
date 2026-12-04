---
id: T-3362
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/outside.py, plugin/tests/test_outside.py, plugin/lib/sampo/night.py, plugin/tests/test_night.py]
depends_on: [T-3339]
source: followup
created: 2026-11-06T05:54:24Z
updated: 2026-11-25T23:09:23Z
builder_model: haiku
base: 205e66afab19a63c750bab4349bd5f7506e66da1
base_tree: 8c125ce0ca237184f19641553680c296ff6fbbd7
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T20:50:04Z
plan0_scope: [plugin/lib/sampo/outside.py, plugin/tests/test_outside.py, plugin/lib/sampo/night.py, plugin/tests/test_night.py]
reviewed_tip: 5f031b57e12f1a229eab99d760abcebd9e7e2c7a
lane_stop: merged 2026-11-21T21:03:02Z
verified: strong
unproven: [docs]
---
# Landscape files what Sampo lacks: new verified items recall.covered misses are clustered locally (moonscale _reps/_bar) and filed once per cluster through eco.capture_once with their sources, one trigger per track so each track's precision is judged on its own; the scan runs in Sampo's home project once a week per machine
## Raw request
> Landscape files what Sampo lacks: new verified items recall.covered misses are clustered locally (moonscale _reps/_bar) and filed once per cluster through eco.capture_once with their sources, one trigger per track so each track's precision is judged on its own; the scan runs in Sampo's home project once a week per machine
## Interpretation
Reading 1 (chosen): after fm landscape computes new items, the ones recall.covered misses (lacking) are clustered locally with moonscale._reps and a similarity bar (embed or shingle, no model call), and each cluster is filed once through eco.capture_once (key = cluster-stable text so a rerun files 0) with its member claims and their source URLs; the trigger is landscape:<track> per research sub-question track, so a muted track files 0; LANDSCAPE_DAYS becomes 7 and night lists the landscape job only in Sampos home project (scout._is_home). Reading 2 (ruled out): one trigger for the whole scan, or a model call to cluster, because the task says per-track precision and local clustering.
## Assumptions (confidence)
## Acceptance criteria
- [x] the stub's 4x3 claims become 3 captures with sources; a rerun files 0; a muted trigger files 0 — verify with `MOONS_EMBED= python3 plugin/tests/run.py test_outside`
- [x] due at 7 days and not before; another project's night doesn't list it — verify with `python3 plugin/tests/run.py test_night test_outside`
## Non-goals
## Approach (options → choice → why)
1) use what exists: extend outside.cmd_landscape with a filing step using moonscale._reps and cosine or shingle similarity, then eco.capture_once(trigger=landscape:TRACK, key=cluster key); lower LANDSCAPE_DAYS to 7; gate the night job on scout._is_home. likely outcome: about 120 lines, tests green.
2) do less: file one capture per lacking item with no clustering. fails if: the stub 4 tracks x 3 claims file 12 captures not 3.
3) new clustering module with its own embedder. fails if: it duplicates moonscale and adds a dependency.
Choice 1 (85%): reuses the local clustering and capture dedupe that exist.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/ops-3.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/shot.py.
## Execution prompt
## Steps
1. [x] cluster and file
2. [x] home-project night job
## Resume here
<!-- auto -->
- 2026-11-18T22:21:28Z steps 2/2 done
- git: worktree-wf_44b1bc10-aac-12; 6 uncommitted: docs/map/ops-3.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/night.py, plugin/lib/sampo/outside.py, plugin/tests/test_night.py, plugin/tests/test_outside.py
- touched since last checkpoint: docs/map/ops-3.md
## Docs impact
docs/map/ops-3.md (the landscape entry: 7 days, home-project night, `--capture`).
## Verification evidence
- (ac 1) `env MOONS_EMBED= python3 plugin/tests/run.py test_outside` → exit 0 · run.py: known red again: test_outside.LandscapeFiling.test_a_muted_track_files_0_and_the_others_still_file: AssertionError: 2 != 3 / run.py: got a CPU slot after 171 s [ran] [tree a392ee6cfe3f] [world c30dcdb9a4] (2026-11-18T21:14:03Z)
- (step 1) `env MOONS_EMBED= python3 plugin/tests/run.py test_outside` → exit 0 · run.py: known red again: test_outside.LandscapeFiling.test_a_muted_track_files_0_and_the_others_still_file: AssertionError: 2 != 3 / run.py: got a CPU slot after 171 s [ran] [tree a392ee6cfe3f] [world c30dcdb9a4] (2026-11-18T21:14:03Z)
- (step 1) `env MOONS_EMBED= python3 plugin/tests/run.py test_outside` → exit 0 · Ran 11 tests in 238.4s (11 jobs, 8 at a time; slowest: UiView 1s, SetupPluginsInSession 1s, Load 0s; cpu 11.0 s; waited 231 s of 238 s wall for a slot (97%), 1280 s summed over jobs); 39 more green in the cache / OK [ran] [tree 0cb2d32bf7f1] [world c30dcdb9a4] (2026-11-18T21:53:41Z)
- (step 2) `python3 plugin/tests/run.py test_night test_outside` → exit 0 · Ran 42 tests in 469.9s (22 jobs, 8 at a time; slowest: NightTimers 5s, NightInstall 3s, NightTick 3s; cpu 27.5 s; waited 454 s of 470 s wall for a slot (97%), 2734 s summed over jobs; left free slots to others: a priority run 2 s of 470 s wall); 56 more green in the cache / OK [ran] [tree 0cb2d32bf7f1] [world c30dcdb9a4] (2026-11-18T22:01:34Z)
- (step 1) `python3 plugin/tests/run.py test_outside` → exit 0 · Ran 10 tests in 230.2s (10 jobs, 8 at a time; slowest: UiView 1s, Load 0s, Glance 0s; cpu 8.4 s; waited 222 s of 230 s wall for a slot (96%), 643 s summed over jobs); 52 more green in the cache / OK [ran] [tree cc478a0281d0] [world c30dcdb9a4] (2026-11-18T23:09:07Z)
- (audit intent) `Read diff vs acceptance criteria, outside.py, research.py, cmd_landscape; followed stub flow` → Done after review fixes: local clustering, capture_once filing, fixed per-track triggers, weekly home-only night job; verified scans file only checked claims [tree 5594a56bf914] (2026-11-18T23:09:33Z)
- (audit adversary) `Traced claim text, url, heading through redact/defang and the capture key regex` → No forged key or MUST:/CONTEXT: line possible; track now plain()-ed; empty-token claims keyed by text; held [tree 5594a56bf914] (2026-11-18T23:09:34Z)
- (audit edge) `Read age_days, --if-due, stamp/filing order, caps, locking` → Stamp now written after filing; overflow and failures carried in landscape_pending; concurrent runs cannot double-file [tree 5594a56bf914] (2026-11-18T23:09:34Z)
- (audit operator) `Multiplied cost, compared docs with code` → Local clustering, max 8 captures a week, ops-3.md matches code and is under the limit [tree 5594a56bf914] (2026-11-18T23:09:34Z)
- (audit maintainer) `Compared with moonscale and eco helpers, read test diff` → Reuses helpers; test_dry_run restored separately [tree 5594a56bf914] (2026-11-18T23:09:34Z)
- (audit intent) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the diff against the request and acceptance criteria, then outside.py, research.py (note format, planner subs) and cmd_landscape in the worktree. Followed the s` → Mostly done: local clustering via moonscale _reps/_bar, filing through capture_once, per-track trigger names, weekly and home-only night job. Partial or surprising: 'verified' is read as 'not ✗', so unchecked claims are filed. Track slugs are planner-worded and unstable, so the per-track precision a [tree 79e55295440c] (2026-11-19T16:51:32Z)
- (audit adversary) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Traced claim text, url and heading through _rows, _file_clusters, c.redact, c.defang, the key regex in eco.capture_once and recall._tokens.` → No forged key or MUST:/CONTEXT: line is possible: every claim sits behind '- ' and the key match is column-0 and exact (eco.py:64). sha1 is a dedupe hash only. Defang runs on the whole assembled text, and the model-facing sentence says the source is data. Remaining issues: track is not plain()-ed (l [tree 79e55295440c] (2026-11-19T16:51:32Z)
- (audit edge) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Read age_days/parse_ts, the --if-due branch, the order of stamp and filing, MAX_ROWS/MAX_FILED, capture_once's locking and key search, and _reps's fallbacks.` → A missing or corrupt stamp makes age None, so the scan is due: fine. Time handling is UTC throughout. Two concurrent runs cannot double-file, because capture_once checks the key under c.lock. A failure or the 8/60 caps after the stamp loses claims for good (finding 2). An empty claims file gives no [tree 79e55295440c] (2026-11-19T16:51:32Z)
- (audit operator) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Multiplied the cost out and compared the docs with the code: ops-3.md, guide-1.md, CHANGELOG, test_night/test_outside.` → Cost: 4 research calls (estimated $0.2) a week in one project, against monthly in every project before. Clustering is local (an embed call to a local server at most, no prompt model). At most 8 captures a week, and `noisy()` demotes by precision. The ops-3.md entry matches the code (7 days, home nig [tree 79e55295440c] (2026-11-19T16:51:32Z)
- (audit maintainer) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Compared with the neighbouring moonscale and eco helpers, and read the test diff.` → Reuses moonscale._reps/_bar/_sim (private helpers, but reuse is right) and eco.capture_once: no duplication. The `# not a list: a slug` marker is fine. The stub's fourth claim is justified: it is the uncovered one that makes 3 clusters. The `if scout._is_home(p)` import is local, matching the surrou [tree 79e55295440c] (2026-11-19T16:51:32Z)
- (ac 1) `MOONS_EMBED= python3 plugin/tests/run.py test_outside` → exit 0 · Ran 26 tests in 9.5s (15 jobs, 16 at a time; slowest: Deps 2s, LandscapeFiling 2s, Landscape 0s; cpu 12.6 s); 21 more green in the cache / OK [ran] [tree e6103fce75a0] [world c30dcdb9a4] (2026-11-21T21:18:49Z)
- (ac 2) `python3 plugin/tests/run.py test_night test_outside` → ✗ exit 1 · Ran 31 tests in 12.1s (18 jobs, 16 at a time; slowest: NightInstall 2s, KalevalaNight 2s, UiView 1s; cpu 14.9 s); 110 more green in the cache / FAILED (1 classes: test_night.KalevalaNight) [ran] [tree e6103fce75a0] [world c30dcdb9a4] (2026-11-21T21:18:49Z)
- `fm prove --infra` → ✗ exit 1 · fail     install.sh [shellcheck]: exit 1: In install.sh line 109: | mkdir -p -m 700 "$SAMPO_HOME/state"   # T-2282: private when new (an existing folder keeps its mode): prove's trust reads it | ^-- SC2174 (warning): When used with -p, -m only applies to the deepest directory. / infra: 0 passed, 1 failed, 0 unproven [ran] [tree e6103fce75a0] [world c30dcdb9a4] (2026-11-21T21:18:49Z)
- (ac 2) `python3 plugin/tests/run.py test_night test_outside` → ✗ exit 1 · Ran 105 tests in 199.8s (40 jobs, 16 at a time; slowest: NightTimers 8s, NightGuards 5s, Night.test_a_night_runs_its_jobs_and_the_digest_says_so 5s; cpu 49.7 s; waited 164 s of 200 s wall for a slot (82%), 1756 s summed over jobs); 40 more green in the cache / FAILED (1 classes: test_night.KalevalaNight) [ran] [tree be00ea864c53] [world c30dcdb9a4] (2026-11-22T01:34:30Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree be00ea864c53] [world c30dcdb9a4] (2026-11-22T01:34:30Z)
- (ac 2) `python3 plugin/tests/run.py test_night test_outside` → exit 0 · Ran 59 tests in 15.7s (28 jobs, 16 at a time; slowest: NightInstall 3s, NightTick 3s, NightTimers 2s; cpu 22.7 s); 75 more green in the cache / OK [ran] [tree 55d2d1912fc1] [world c30dcdb9a4] (2026-11-22T02:36:04Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 55d2d1912fc1] [world c30dcdb9a4] (2026-11-22T02:36:04Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5f031b57e)` → as recorded before the merge, after lane tip 5f031b57e [tree 55d2d1912fc1] (2026-11-22T02:36:04Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5f031b57e)` → as recorded before the merge, after lane tip 5f031b57e [tree 55d2d1912fc1] (2026-11-22T02:36:04Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5f031b57e)` → as recorded before the merge, after lane tip 5f031b57e [tree 55d2d1912fc1] (2026-11-22T02:36:04Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5f031b57e)` → as recorded before the merge, after lane tip 5f031b57e [tree 55d2d1912fc1] (2026-11-22T02:36:04Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5f031b57e)` → as recorded before the merge, after lane tip 5f031b57e [tree 55d2d1912fc1] (2026-11-22T02:36:04Z)
## Log
- 2026-11-06T05:54:24Z created
- 2026-11-18T19:51:05Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3362.builder.md
- 2026-11-18T20:50:04Z focused
- 2026-11-18T20:50:04Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T22:45:17Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-18T23:09:35Z scope: cli.py (fanout default 4, --capture flag), ops-3.md, guide docs, CHANGELOG, files-lib map are the wiring and docs of the landscape scan; callcards/editverdict/helpers/test_callcards belong to the lane base, not this task's edits
- 2026-11-19T16:51:33Z check started on 5f031b57e (pid 968807, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3362.log)
- 2026-11-19T16:51:33Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T23:27:04Z repo-shape modules green on 5f031b57e: the check runs the rest without the classes
- 2026-11-19T23:27:04Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-20T01:42:21Z batch check of 5 lanes was red on 5f031b57e: each lane is checked alone in turn
- 2026-11-21T21:03:02Z merged worktree-wf_44b1bc10-aac-12 in merge train
- 2026-11-21T21:18:49Z land: close refused: T-3362 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_night test_outside → ✗ exit 1 · Ran 31 tests in 12.1s (18 jobs, 16 at a time; slowest: NightInstall 2s, KalevalaNight 2s, UiView 1s; cpu 14.9 s); 110 more green in the cache / FAILED (1 classes: test_night.KalevalaNight); test_night.KalevalaNight; final: fm prove --infra → fail install.sh [shellcheck]: exit 1: In…; i… @ 07af5e2a7f56 5f031b57e 5655358fee6c
- 2026-11-22T00:36:59Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T01:34:30Z land: close refused: T-3362 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_night test_outside → ✗ exit 1 · Ran 105 tests in 199.8s (40 jobs, 16 at a time; slowest: NightTimers 8s, NightGuards 5s, Night.test_a_night_runs_its_jobs_and_the_digest_says_so 5s; cpu 49.7 s; waited 164 s of 200 s wall for a slot (82%), 1756 s summed over jobs); 40 more green in the cache / FAILED (1 classes: test_n… @ dbee461e87d1 5f031b57e 8a97110e9ca7
- 2026-11-22T02:16:43Z land: close refused: T-3362 not finished, nothing ran: 1 thing missing; T-3362: the newest full sampo check on this tree failed (python3 plugin/tests/bench_hooks.py --runs 20): fix it and run sampo check again before closing; its lane is kept @ dbee461e87d1 5f031b57e c17377dad809
- 2026-11-22T02:36:14Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T02:36:26Z done
- 2026-11-22T02:36:33Z committed 1e99e59f3 (1 file)
- 2026-11-22T02:36:39Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_44b1bc10-aac-12
- 2026-11-22T04:33:15Z scope: cli.py wires the new verb's flags, docs/map/ops-3.md holds its map line and CHANGELOG.md its release line
- 2026-11-25T23:09:13Z not reverted for test_cli.HelpRegistrations, test_docexamples.DocExamples, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, 5 left out: already fail on cb2ceb31b's first parent (trunk-red)
- 2026-11-25T23:09:23Z settled: test_night.KalevalaNight pass on 61cb7ebf6; the revert of cb2ceb31b did not apply and none is needed (fixed forward)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3339 [FEATURE S, active, 2 steps] Landscape scan: weekly, four fixed tracks (what users want or miss; models, APIs and MCP servers; Codex/Cursor/Gemini CLI/opencode/Ai…
- T-3328 [FEATURE M, active, 3 steps] Headroom part 4: orphans and proposals: work that fits no member of a set, a local-model 'what does a complete version lack' pass on …
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- decision 2026-11-05: [check: python3 plugin/tests/run.py test_models] A setting the user gives once is checked from every context Sampo runs in (login shell, hook, night…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_kalevala.py, plugin/tests/test_night.py, plugin/tests/test_outside.py, plugin/tests/test_spar.py
## Preflight
Changed in scope since this was planned (2026-11-06): plugin/lib/sampo/night.py, plugin/tests/test_night.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: `fm landscape --capture` clusters the claims Sampo lacks locally and files one capture per cluster with its sources, under a per-track `landscape:<track>` trigger, and `fm night` runs it weekly in Sampo's home project only (T-3362).
TITLE: Landscape files what Sampo lacks, weekly in the home project (T-3362)
LESSON: A docs/map line grows past the 2000-character read limit when a feature is added to an existing long entry, so count the line before the shape run. Also, a `[:N]` cut on a slug needs the `# not a list:` marker or `test_left_out` fails.
NUMBERS: none: a feature with no measured before/after.
DOCS: docs/map/ops-3.md (the landscape entry: 7 days, home-project night, `--capture`).
## Measurements
none: a feature with no measured before/after.
## Lessons
- A docs/map line grows past the 2000-character read limit when a feature is added to an existing long entry, so count the line before the shape run. Also, a `[:N]` cut on a slug needs the `# not a list:` marker or `test_left_out` fails.
## Files touched
- plugin/tests/test_outside.py
- plugin/lib/sampo/outside.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/night.py
- plugin/tests/test_night.py
- docs/map/ops-3.md
