---
id: T-3845
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T05:18:10Z
updated: 2026-11-23T08:38:52Z
base_note: 
builder_model: haiku
base: 205e66afab19a63c750bab4349bd5f7506e66da1
base_tree: 8c125ce0ca237184f19641553680c296ff6fbbd7
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-19T03:40:00Z
plan0_scope: []
reviewed_tip: 76dcd6bc29f32856043032acec1ed9665f36f0e6
lane_stop: merged 2026-11-21T21:02:59Z
verified: strong
unproven: [docs]
---
# sampo scorecard: the direction's measures (research/direction.md §8) computed model-free, and the hourly tick turns one past its bar for two ticks into a task
## Raw request
> sampo scorecard: the direction's measures (research/direction.md §8) computed model-free, and the hourly tick turns one past its bar for two ticks into a task
## Interpretation
Reading 1: a new model-free `sampo scorecard` verb that computes the seven measures in the direction's section 8 table (user asks not landed, landed not shipped, lanes waiting, agent CPU share, tokens per closed task, steers per day, Kalevala towers climbing), each with a bar and a pass/fail mark, plus a drift rule in the hourly tick that captures one task after two misses in a row.
Reading 2: extend plugin/lib/sampo/selfcheck.py (it already runs in the tick and holds some of these measures as Hit lines). Ruled out as the whole answer: selfcheck's checks are tell-or-act lines with a time threshold, not numbers with a bar; none counts consecutive ticks, tokens per task or tower generations, and the verb needs `--json` output.
Chosen: Reading 1, as a new plugin/lib/sampo/scorecard.py that reuses selfcheck's reads where they exist. The name is free: `bench.scorecard` and `exam scorecard` are other verbs.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo scorecard prints each measure (user asks not landed: count and oldest; landed not shipped; lanes waiting; agent CPU share; tokens per closed task; steers per day; Kalevala towers climbing) with its bar and a pass/fail mark, --json too — verify with `nice -n 10 python3 plugin/tests/run.py test_scorecard`
- [x] a measure past its bar on two ticks in a row captures one open task naming it, its value and its bar; nothing when it recovers; no duplicate while one is open — verify with `nice -n 10 python3 plugin/tests/run.py test_scorecard -k drift`
## Non-goals
## Approach (options → choice → why)
1) use what exists: a new plugin/lib/sampo/scorecard.py, one function per measure returning name, value, bar, ok, detail; reuse the reads behind selfcheck.unshipped and selfcheck.asks_waiting (pulled into helpers), cpu.goal, steermeter.rate, kalevala.py _manifest (tower generation), the ledger and cost.py for tokens per closed task, train.py for lanes waiting; bars as named constants; sampo scorecard [--json] in cli.py and listed by sampo which; per-tick pass/fail state file like selfcheck-act.json; a drift pass from night.tick calling eco.capture_once once after two failed ticks in a row. likely outcome: about 250 lines, no model calls; fails if: a read is slow and needs a cache like live._cached. 2) do less: only the verb with the seven measures and --json, no tick drift pass. likely outcome: about 150 lines, half the criteria; fails if: the second criterion (task after two misses) is not met. 3) make each measure a selfcheck.CHECKS Hit. likely outcome: free tick wiring; fails if: there is no number-and-bar table or --json, and act back-off rules do not do two ticks in a row then capture. 4) parse the direction section 8 table at run time. fails if: the Now column is prose so the parse is brittle. Choice 1 (85%): bars stay named constants, reads are reused, drift state per measure so a recovery clears it; it fully meets both criteria with known reads.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_selfcheck.py, docs/map/files-lib-3.md, MASTER.md, plugin/tests/test_fits.py, plugin/lib/sampo/night.py.
## Execution prompt
## Steps
1. [x] read each measure from what Sampo already records (briefs, ledger, cpu, cost, kalevala manifest); bars as constants named for the direction
2. [x] the tick's model-free pass computes it and captures drift (eco.capture_once)
3. [x] docs: README/MASTER.md bullet, docs/map line, the fm shim if a new module
## Resume here
<!-- auto -->
- 2026-11-19T03:44:26Z step 1/3: read each measure from what Sampo already records (briefs, ledger, cpu, cost, kalevala manifest); bars as constants named for the direction
- git: worktree-wf_4bb0c67a-177-7; 3 uncommitted: plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/scorecard.py, plugin/tests/test_scorecard.py
- touched since last checkpoint: plugin/lib/sampo/selfcheck.py, plugin/tests/test_scorecard.py, plugin/lib/sampo/scorecard.py
## Docs impact
README.md bullet, MASTER.md fmscorecard bullet, docs/map/files-lib-4.md line (1608 chars), plugin/lib/fmscorecard.py shim
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_scorecard -k measure` → exit 0 · Ran 6 tests in 5.7s (1 jobs, 8 at a time; slowest: Scorecard 3s; cpu 1.4 s) / OK [ran] [tree ee730dbbddc4] [world c30dcdb9a4] (2026-11-19T03:47:38Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_scorecard -k drift` → exit 0 · Ran 8 tests in 17.7s (1 jobs, 8 at a time; slowest: Scorecard 1s; cpu 1.6 s) / OK [ran] [tree ee730dbbddc4] [world c30dcdb9a4] (2026-11-19T03:48:04Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_docs -k master` → exit 0 · Ran 5 tests in 1.7s (4 jobs, 8 at a time; slowest: MapShards 0s, MasterShape 0s, PluginFiles 0s; cpu 1.1 s) / OK [ran] [tree d345b29e8d82] [world c30dcdb9a4] (2026-11-19T03:59:22Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_scorecard` → exit 0 · Ran 1 tests in 3.7s (1 jobs, 8 at a time; slowest: GenesisDraft 0s; cpu 2.7 s); 21 more green in the cache / OK [ran] [tree d345b29e8d82] [world c30dcdb9a4] (2026-11-19T03:59:28Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_scorecard -k drift` → exit 0 · Ran 8 tests in 1.8s (1 jobs, 8 at a time; slowest: Scorecard 0s; cpu 1.1 s) / OK [ran] [tree d345b29e8d82] [world c30dcdb9a4] (2026-11-19T03:59:31Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_scorecard test_selfcheck` → exit 0 · Ran 1 tests in 4.0s (1 jobs, 8 at a time; slowest: GenesisDraft 0s; cpu 3.4 s); 45 more green in the cache / OK [ran] [tree 5b5bab9c2eb1] [world c30dcdb9a4] (2026-11-19T04:03:28Z)
- (audit intent) `read brief, diff, scorecard.py, night tick wiring, capture_once vs both ACs` → approve; ACs met structurally, asks-cap finding fixed in 87f3d30ee [tree 5594a56bf914] (2026-11-19T04:04:01Z)
- (audit adversary) `traced scorecard text and state into captures` → no exploit; text sanitized, state per project [tree 5594a56bf914] (2026-11-19T04:04:02Z)
- (audit edge) `walked compute, drift, gap, capture_once edge inputs` → asks cap fixed with test; join under mute and 31 min gap are low, noted [tree 5594a56bf914] (2026-11-19T04:04:03Z)
- (audit operator) `multiplied per-tick cost of tokens scan` → tokens cached 24h in tokens.json, fixed with test; tick wiring safe [tree 5594a56bf914] (2026-11-19T04:04:03Z)
- (audit maintainer) `read extraction, tests, shim` → extraction behavior-preserving; nits low [tree 5594a56bf914] (2026-11-19T04:04:05Z)
- (audit intent) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the brief, diff, checklists, scorecard.py, night.py tick wiring, eco.capture_once and cli registration against the two acceptance criteria. I could not run the` → Verdict: approve with nits, changes needed for the asks measure. (1) Seven measures with bar and pass/fail mark, with --json: met by code and tests (cmd_scorecard, line(), the verb registered at cli.py:9255 under the global --json); the tests were not run. (2) Two ticks in a row past the bar capture [tree efa79fa0e76c] (2026-11-19T16:51:34Z)
- (audit adversary) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Traced where scorecard text and state come from: project-local scorecard.json read with a torn-file fallback, written with write_atomic, text through c.plain/c.fi` → No verified exploit. Brief or transcript-derived text is sanitized before it reaches a capture, and state is per project. No path traversal or injection surface found. Not verified at runtime. [tree efa79fa0e76c] (2026-11-19T16:51:34Z)
- (audit edge) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Walked compute, drift, gap and capture_once for edge inputs: empty project, n/a measures, muted or over-budget trigger, old asks, ticks near the gap.` → Two real edge cases. MEDIUM: the asks measure drops asks older than 3 days (passes and resets misses). LOW: the join under mute or budget (the second measure is silently folded into the first capture). LOW: a 31 min gap counts as consecutive. n/a (an exception in one measure becomes ok None, never a [tree efa79fa0e76c] (2026-11-19T16:51:34Z)
- (audit operator) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Multiplied out the per-tick cost: tokens scan of 7 days of transcripts times 48 ticks per day times the number of projects; checked the night.py try/except wrappin` → MEDIUM cost finding on the tokens measure (uncached rescan on every counted tick). The tick wiring is safe: scorecard failure adds a 'scorecard:' note and never costs the tick (tested). The cpu measure is machine-global, so each project files its own task for the same machine-wide miss. What changes [tree efa79fa0e76c] (2026-11-19T16:51:35Z)
- (audit maintainer) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Read scorecard.py, the selfcheck extraction (unshipped_read, concern_rows, open_asks), tests and the shim.` → Extraction is behavior-preserving. Nits: redundant list re-creation in asks(), tautological assert, wall-clock age_days, a misleading shim docstring, a cli.py spacing slip, and the naming overlap with 'sampo exam scorecard'. Test gaps: refile after 24 ticks, n/a rendering, no real compute through ni [tree efa79fa0e76c] (2026-11-19T16:51:35Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_scorecard` → exit 0 · Ran 24 tests in 6.4s (2 jobs, 16 at a time; slowest: Scorecard 1s, GenesisDraft 0s; cpu 6.2 s) / OK [ran] [tree fa17f31e4dbd] [world c30dcdb9a4] (2026-11-22T01:49:11Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_scorecard -k drift` → exit 0 · Ran 8 tests in 1.1s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 0.9 s) / OK [ran] [tree fa17f31e4dbd] [world c30dcdb9a4] (2026-11-22T01:49:11Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree fa17f31e4dbd] [world c30dcdb9a4] (2026-11-22T01:49:11Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 76dcd6bc2)` → as recorded before the merge, after lane tip 76dcd6bc2 [tree fa17f31e4dbd] (2026-11-22T01:49:11Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 76dcd6bc2)` → as recorded before the merge, after lane tip 76dcd6bc2 [tree fa17f31e4dbd] (2026-11-22T01:49:11Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 76dcd6bc2)` → as recorded before the merge, after lane tip 76dcd6bc2 [tree fa17f31e4dbd] (2026-11-22T01:49:11Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 76dcd6bc2)` → as recorded before the merge, after lane tip 76dcd6bc2 [tree fa17f31e4dbd] (2026-11-22T01:49:11Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 76dcd6bc2)` → as recorded before the merge, after lane tip 76dcd6bc2 [tree fa17f31e4dbd] (2026-11-22T01:49:11Z)
## Log
- 2026-11-08T05:18:10Z created
- 2026-11-19T03:39:32Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3845.builder.md
- 2026-11-19T03:40:00Z focused
- 2026-11-19T03:40:00Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-19T03:59:47Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T04:22:08Z andon answered: direction.md lives machine-local in the project's state research folder, not the repo; its section 8 lists the pillars' measures with 2026-11-08 'now' values and one explicit bar (agent CPU goal 10%). The builder's named-constant bars stand as first calibrations; the self-aware pillar (asks repeated) stays with the profile, as section 8 says
- 2026-11-19T16:51:35Z check started on 76dcd6bc2 (pid 969596, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3845.log)
- 2026-11-19T16:51:35Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T17:42:53Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:02:59Z merged worktree-wf_4bb0c67a-177-7 in merge train
- 2026-11-21T21:10:35Z land: close refused: T-3845 not finished, nothing ran: 1 thing missing; self docs: MASTER.md doesn't name the module fleet; its lane is kept @ 434b9aaeee08 76dcd6bc2 5655358fee6c
- 2026-11-22T00:36:59Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T01:49:16Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T01:49:32Z done
- 2026-11-22T01:49:36Z committed 49b15bde8 (1 file)
- 2026-11-22T01:49:39Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_4bb0c67a-177-7
- 2026-11-23T08:38:52Z not reverted: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, test_run.EnvClassified already fail on b31a37339's first parent
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4118 [FEATURE L, done, 5 steps] FEATURE!: detectors act and escalate instead of printing: each self-check (asks waiting,… — lesson: a detector whose only output is a l…
- T-4185 [FEATURE L, done, 4 steps] STEER 2026-11-10 (verbatim): 'and its not just those things either, i want the AI to… — lesson: A parent whose parts each closed with t…
- research steer-audit-2026-11-10: 134 steers found in 262 user messages (about 40 of the 262 are Sampo's own live-test prompts typed into test sessions, not steers; the r…
- decision 2026-11-08: [costly] T-3843: Kalevala's sessions run in the night's rounds and on demand (sampo kalevala step), not in the hourly tick, which stays model-free b…
## Close fields
CHANGELOG: `sampo scorecard` reads the direction's seven measures (asks not landed, landed not shipped, lanes waiting, agent CPU share, tokens per closed task, steers per day, Kalevala towers climbing) against named bars, and the hourly tick captures one task for a measure past its bar on two ticks in a row (T-3845)
TITLE: sampo scorecard and the tick's drift capture (T-3845)
LESSON: A pass the Stop-hook sweep and the hourly timer both run needs a gap rule, or two ticks seconds apart count as two in a row, and a "no previous tick" marker must be None, never 0, or a small test clock lands inside the gap.
NUMBERS: none: a new report and tick pass; no baseline metric existed (sampo scorecard takes about 1.8 s on the worktree, which has no transcripts)
DOCS: README.md bullet, MASTER.md fmscorecard bullet, docs/map/files-lib-4.md line (1608 chars), plugin/lib/fmscorecard.py shim
## Measurements
none: a new report and tick pass; no baseline metric existed (sampo scorecard takes about 1.8 s on the worktree, which has no transcripts)
## Lessons
- A pass the Stop-hook sweep and the hourly timer both run needs a gap rule, or two ticks seconds apart count as two in a row, and a "no previous tick" marker must be None, never 0, or a small test clock lands inside the gap.
## Files touched
- plugin/tests/test_scorecard.py
- plugin/lib/sampo/selfcheck.py
- plugin/lib/sampo/scorecard.py
- plugin/lib/sampo/cli.py
- plugin/lib/fmscorecard.py
- plugin/lib/sampo/night.py
- README.md
- MASTER.md
- docs/map/files-lib-4.md
- ANDON.md
