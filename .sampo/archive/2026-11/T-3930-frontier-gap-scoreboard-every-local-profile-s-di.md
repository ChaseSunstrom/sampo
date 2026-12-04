---
id: T-3930
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/live.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/night.py, plugin/tests/test_exam_gap.py, plugin/web/live/board.js, research/frontier-gap.md, CHANGELOG.md]
depends_on: [T-3929]
source: user
created: 2026-11-08T15:44:52Z
updated: 2026-11-09T07:45:27Z
base_note: Calibration: this plan states Choice 60% where FEATURE M closes (692) held on the first finish 94% of the time: 34 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-08T16:30:05Z
rival_split: true
builder_model: sonnet
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-08T18:18:52Z
plan0_scope: []
builder_returned: 2026-11-08T18:47:44Z
recoveries: [red_after_merge@2026-11-09T06:21:28Z]
base: 09350a0dc3ba37658ae2b43eca545f7e9a84ecbf
base_tree: 375d80a23e4575f71661521baeffe0f9dc87bc57
verified: strong
unproven: [docs]
lane_stop: merged 2026-11-09T07:40:44Z
lane_verified: 49075ce319d41b5d809f9bb274f76f8394cb4f88
---
# Frontier-gap scoreboard: every local profile's distance from Claude measured on the same held-out exams, tracked night over night, so each uplift change shows whether it closed the gap
## Raw request
> Frontier-gap scoreboard: every local profile's distance from Claude measured on the same held-out exams, tracked night over night, so each uplift change shows whether it closed the gap
## Interpretation
Reading A (chosen): a sampo exam gap verb over the saved Louhi exam runs, plus a Claude reference arm (Haiku every run, Sonnet weekly) on the same seeds and held-out split, through exam run --agent foreman --model. The night's model bench (fixed by T-3929) appends one gap row per profile, and a trend credits uplift changes by paired comparison. Reading B: compare against published leaderboard numbers. Rejected: different tasks, harness and seeds make the gap meaningless.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo exam gap runs (or reuses) a Claude reference arm (Haiku, and Sonnet weekly; --agent foreman --model) on the same Louhi seeds and held-out split the local profiles ran, and prints per profile and per kind: pass %, the reference's pass %, the gap in points, fixed/found counts and the top failure classes; rows saved in state with the git revision — verify with `python3 plugin/tests/run.py test_exam_gap`
- [x] the night's model bench appends a gap row per profile (reference reruns at most weekly, within the night's spend limit), and sampo exam gap --trend shows each profile's gap over the last 14 runs with the commits between them, so an uplift change is credited or not by a paired comparison, never by one run — verify with `python3 plugin/tests/run.py test_exam_gap`
- [x] the live page's models panel shows the gap per profile as a trend (a real chart, not a bar list) — verify with `python3 plugin/tests/run.py test_exam_gap test_live`
## Non-goals
## Approach (options → choice → why)
1. Do less: gap table only, reference run by hand once, no night rows, no chart. Fails if: the gap is never re-measured and uplift changes go uncredited (today: no reference arm at all). Likely outcome: one number that goes stale. 2. Chosen: the gap verb with reference reuse within 7 days, gap rows from the night bench within its spend limit, --trend with the commits between runs, a paired-credit rule (same seeds, both arms), and a live models-panel trend chart. Fails if: the night's spend limit is 0 USD (the reference arm costs money): the reference then runs only from a session or a granted budget, and that is shown in the output. Likely outcome: first real table qwen 7% vs Haiku N%. 3. Score with LLM-judge on free-form tasks. Fails if: judge noise swamps a few-point gap. Likely outcome: unusable trend. Why 2: same exams, paired, so a change's credit is real.
4. Use what exists: exam run --agent foreman --model already runs any model on the Louhi seeds and saves runs; the gap verb is a reader over those plus one reference run. Likely outcome: no new runner.
Choice 2 (60%): the paired trend is the point; the spend limit may hold the reference to session-run weekly.
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/lib/fmgenesis.py, plugin/lib/fmcli.py, plugin/tests/test_genesis.py, plugin/lib/fmexam.py; past FIXes T-2086, T-2100, T-2101, T-2110, T-2114.
## Execution prompt
## Steps
1. [x] red tests: plugin/tests/test_exam_gap.py (gap table from saved runs, reference reuse within a week, trend with commits, paired-credit rule)
2. [x] sampo exam gap verb over the saved exam runs + a reference arm runner reusing exam run --agent foreman --model
3. [x] night model bench writes gap rows; the live page's models panel draws the trend
4. [x] docs (MASTER.md, research note with the first real gap table); sampo check --affected and commit
## Resume here
<!-- auto -->
- 2026-11-08T18:25:44Z step 1/4: red tests: plugin/tests/test_exam_gap.py (gap table from saved runs, reference reuse within a week, trend with commits, paired-credit rule)
- git: worktree-agent-a2b3598ff0c1d415f; 6 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/live.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/night.py, plugin/web/live/board.js, plugin/tests/test_exam_gap.py
- touched since last checkpoint: plugin/lib/sampo/cli.py, plugin/lib/sampo/live.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/night.py, plugin/web/live/board.js, plugin/tests/test_exam_gap.py
## Docs impact
research/frontier-gap.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_exam_gap` → ✗ exit 1 · Ran 7 tests in 182.7s (1 jobs, 16 at a time; slowest: Gap 2s; cpu 4.3 s) / FAILED (1 classes: test_exam_gap.Gap) [ran] [tree 34a0c79c19e9] [world 3c28630d6b] (2026-11-08T18:25:09Z)
- (step 1) `python3 plugin/tests/run.py test_exam_gap` → exit 0 · Ran 0 tests in 3.4s (0 jobs, 16 at a time; slowest: ; cpu 2.8 s); 7 more green in the cache / OK [ran] [tree 6f6e4429beba] [world 3c28630d6b] (2026-11-08T18:28:03Z)
- (step 2) `python3 plugin/tests/run.py test_exam_gap` → exit 0 · Ran 0 tests in 3.0s (0 jobs, 16 at a time; slowest: ; cpu 2.6 s); 7 more green in the cache / OK [ran] [tree 6f6e4429beba] [world 3c28630d6b] (2026-11-08T18:28:07Z)
- (step 3) `python3 plugin/tests/run.py test_exam_gap` → exit 0 · Ran 0 tests in 3.0s (0 jobs, 16 at a time; slowest: ; cpu 2.6 s); 7 more green in the cache / OK [ran] [tree 6f6e4429beba] [world 3c28630d6b] (2026-11-08T18:28:11Z)
- (step 4) `test -s research/frontier-gap.md` → exit 0 · (no output) [ran] [tree 6f6e4429beba] [world 3c28630d6b] (2026-11-08T18:28:11Z)
- (audit self) `read the louhi frontier-gap section, night step, live gap_series, board.js DRAW.models after review-fix commit f4a76cad7: pass rates over the intersection of answered held-out ids with n, the reference answers the profile's ids, ref_due/refs filter agent foreman with held-out answers, gap_series from saved rows with no git, chart scales lo=min(0,..) with an empty-state label; test_exam_gap 11, test_live/test_night/test_board 202 green per builder` → no issues after the fixes [tree 5e0d6dec82fc] (2026-11-08T18:47:54Z)
- (audit edge) `the reviewer's cases re-checked against the fixes: no gap.jsonl, one row, zero paired scenarios (no row), negative gap, empty and one-point chart (node drawing test), a line without agent (skipped), reuse under 7 days across runs` → no issues; a second profile answering different ids in the same run may pair empty (noted by the builder) [tree 5e0d6dec82fc] (2026-11-08T18:47:54Z)
- (audit operator) `spend: paid reference only with --ref or the night step, skipped when sensitive or degraded, estimated as exam-arm, weekly across runs; live page: no subprocess per poll` → no issues; the chart has not been seen in a browser: screenshot the models panel after the land [tree 5e0d6dec82fc] (2026-11-08T18:47:54Z)
- (ac 1) `python3 plugin/tests/run.py test_exam_gap` → exit 0 · Ran 11 tests in 19.0s (1 jobs, 16 at a time; slowest: Gap 3s; cpu 6.8 s) / OK [ran] [tree a1ae72c88bec] [world 3c28630d6b] (2026-11-09T06:28:25Z)
- (ac 2) `python3 plugin/tests/run.py test_exam_gap` → exit 0 · Ran 0 tests in 4.8s (0 jobs, 16 at a time; slowest: ; cpu 3.0 s); 11 more green in the cache / OK [ran] [tree a1ae72c88bec] [world 3c28630d6b] (2026-11-09T06:28:31Z)
- (ac 3) `python3 plugin/tests/run.py test_exam_gap test_live` → exit 0 · Ran 53 tests in 120.1s (35 jobs, 16 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 34s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 34s [ran] [tree a1ae72c88bec] [world 3c28630d6b] (2026-11-09T06:30:32Z)
- (step 4) `python3 plugin/tests/run.py test_exam_gap test_left_out test_evolve test_docs test_night` → exit 0 · Ran 42 tests in 124.9s (22 jobs, 16 at a time; slowest: Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 3s, Night.test_a_night_runs_its_jobs_and_the_digest_says_so 3s, Doc [ran] [tree a1ae72c88bec] [world 3c28630d6b] (2026-11-09T06:32:38Z)
- (ac 1) `python3 plugin/tests/run.py test_exam_gap` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T06:28:31Z [ran] [tree a1ae72c88bec] [world 3c28630d6b] (2026-11-09T06:32:43Z)
- (ac 2) `python3 plugin/tests/run.py test_exam_gap` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T06:28:31Z [ran] [tree a1ae72c88bec] [world 3c28630d6b] (2026-11-09T06:32:43Z)
- (ac 3) `python3 plugin/tests/run.py test_exam_gap test_live` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T06:30:32Z [ran] [tree a1ae72c88bec] [world 3c28630d6b] (2026-11-09T06:32:43Z)
- (audit intent) `self: read the louhi.py gap code, the night hook, the cli verb and the board.js panel on today's tree: the gap compares each local profile and the Claude reference only on held-out ids both answered (local_ids hands the reference the profile's exact ids); the reference reruns at most once per GAP_REF_DAYS across all runs (gap_pending looks at any run), within the night's spend limit; saved rows are keyed by run, profile and the local line's time so a rerun adds nothing twice; gap_credit pairs two rows on the same run and calls a change credited or hurt only at McNemar p under 0.05; the trend lists the commits between rows with joinmore (fixed here: a silent [:4] cut failed test_left_out on the merge)` → the brief asks for a measured local-vs-Claude gap per profile, re-measured nightly and drawn as a trend so an uplift change shows; all three hold, though no paid reference run has happened yet, so the table is empty until the night spends one [tree a1ae72c88bec] (2026-11-09T06:32:43Z)
- (audit edge) `self: read the louhi.py gap code, the night hook, the cli verb and the board.js panel on today's tree: the gap compares each local profile and the Claude reference only on held-out ids both answered (local_ids hands the reference the profile's exact ids); the reference reruns at most once per GAP_REF_DAYS across all runs (gap_pending looks at any run), within the night's spend limit; saved rows are keyed by run, profile and the local line's time so a rerun adds nothing twice; gap_credit pairs two rows on the same run and calls a change credited or hurt only at McNemar p under 0.05; the trend lists the commits between rows with joinmore (fixed here: a silent [:4] cut failed test_left_out on the merge)` → no reference line in the week (pending, not an error), a profile with no held-out answers (no row), rows on different runs (not paired, no credit), a zero denominator (share guarded), a trend with more than 4 commits between rows (count shown) [tree a1ae72c88bec] (2026-11-09T06:32:43Z)
## Log
- 2026-11-08T15:44:52Z created
- 2026-11-08T18:18:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3930.builder.md
- 2026-11-08T18:18:52Z focused
- 2026-11-08T18:18:52Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-08T18:33:15Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-08T18:34:16Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-08T18:42:58Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-08T18:47:40Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-08T18:47:44Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-08T22:08:12Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 429 affected test module(s), failing test_evolve.Evolve, test_left_out.LeftOut; blamed: bisection, 3 probe(s) of only test_evolve.Evolve, test_left_out.LeftOut
    - ['louhi.py:4455: out.append(f"    {str(r.get(\'rev\') or \'\')[:7]} '
    -  '{r[\'gap\']}: {r.get(\'credit\') or \'\'} <- " + "; '
    -  '".join(r["commits"][:4]))']
    
    ----------------------------------------------------------------------
    Ran 3 tests in 0.134s
    
    FAILED (failures=1)
    
      failed class: test_evolve.Evolve
      failed class: test_left_out.LeftOut
    
    Ran 7061 tests in 337.9s (1642 jobs, 16 at a time; slowest: JudgmentKinds 70s, Rendered 53s, Ship 45s; cpu 3573.7 s); 947 more green in the cache
    
    FAILED (2 classes: test_evolve.Evolve, test_left_out.LeftOut)
- 2026-11-08T23:35:16Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 429 affected test module(s), failing test_evolve.Evolve, test_left_out.LeftOut; blamed: bisection, 3 probe(s) of only test_evolve.Evolve, test_left_out.LeftOut
    - ['louhi.py:4455: out.append(f"    {str(r.get(\'rev\') or \'\')[:7]} '
 …
- 2026-11-09T06:21:28Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a2b3598ff0c1d415f removed, work kept on worktree-agent-a2b3598ff0c1d415f — recovery 1 of 2: red after merge
- 2026-11-09T06:21:29Z lane: ~/.claude/foreman.lanes/T-3930 on foreman/T-3930
- 2026-11-09T06:21:32Z focused
- 2026-11-09T06:28:04Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/live.py', 'plugin/lib/sampo/louhi.py', 'plugin/lib/sampo/night.py', 'plugin/tests/test_exam_gap.py', 'plugin/web/live/board.js', 'research/frontier-gap.md', 'CHANGELOG.md']
- 2026-11-09T06:52:46Z done
- 2026-11-09T07:40:44Z merged foreman/T-3930 in merge train
- 2026-11-09T07:40:47Z lane removed: ~/.claude/foreman.lanes/T-3930
- 2026-11-09T07:45:27Z verified: the full suite is green on 49075ce31, which contains 49075ce31
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Nightly gap report over existing bench results**: a scoreboard that, for each local profile (model/config), computes score deficit vs. a Claude reference on the same held-out exam set, appends one row per night to a history store, and renders deltas per uplift change. Likeliest, since `bench/` (1…
- **Full eval harness**: build the held-out exams, the runner for local profiles and Claude, and the scoreboard. This is the same as the first reading plus new exam content and a runner, and applies if `bench/` has no held-out split or no Claude baseline.
- **Attribution view**: the core ask is linking each gap change to a specific uplift commit or change (CHANGELOG.md entries, `.sampo/tasks/`), with the nightly series secondary. This is a join of the history rows to HEAD and task IDs.
- **Dashboard in the UI**: a panel in `mods/foreman-ui` or `design/sampo/index.html` showing the scoreboard. It is a presentation layer over whatever data the first reading produces.
Approaches:
- **Extend `bench/` with a `gap` subcommand in `plugin/lib/sampo/cli.py` (or `fmcli.py`)**: reads per-profile exam results, normalizes against the stored Claude score on the same exam IDs, and appends JSONL (date, HEAD sha, profile, exam, score, gap) under `bench/` or `.sampo/`. A nightly cron or `fm…
- **Standalone script `bench/gap_scoreboard.py` plus a rendered markdown/HTML artifact**: low coupling with `fmcore.py`, committed output diffed night over night. Weaker integration, but it can be tested against `plugin/tests/fixtures/`.
- **Cache the Claude baseline per exam version**: run Claude once per exam-set hash and reuse it, rerunning only the local profiles each night, which keeps cost down against the $1000 budget. Gap is then computed against a pinned reference with a recorded model ID.
- **Attribution via HEAD sha per row**: each row stores the HEAD and the diff of profile config since the previous row, so "did this change close the gap" is a query over adjacent rows rather than manual annotation.
Failure modes:
- **Held-out leakage**: if exam items appear in `.sampo/research/`, `.sampo/tasks/`, or `.sampo/archive/` (about 6,400 files that profiles or uplift changes may train or prompt from), the gap shrinks artificially. The exam files need excluding from those directories and from any retrieval index the u…
- **Non-comparable rows**: the exam set, grader, or Claude model ID changes between nights, so the series jumps for reasons unrelated to uplift. Rows need an exam-set hash and baseline model ID, and the gap must be compared only within a matching hash.
- **Noise read as progress**: small exam sets and nondeterministic sampling make nightly deltas swing, so a change appears to close the gap by chance. Fixed seeds, repeated runs (like `bench_hooks.py --runs 20`), and confidence intervals are needed before a delta is attributed.
- **Silent missing nights**: a profile that fails or times out produces no row, or a zero score that reads as a huge gap. The scoreboard must distinguish "no data" from "scored 0", and `fm doctor` should flag stale history.
## Dissent
- [x] rival reading: **Nightly gap report over existing bench results**: a scoreboard that, for each local profile (model/config), computes score deficit vs. a Claude reference on the same held-out exam set, appends one row per night to a history store, and renders deltas per uplift change. Likeliest, since `bench/` (1… — answered: same as the plan: gap rows nightly over saved exam runs
- [x] rival reading: **Full eval harness**: build the held-out exams, the runner for local profiles and Claude, and the scoreboard. This is the same as the first reading plus new exam content and a runner, and applies if `bench/` has no held-out split or no Claude baseline. — answered: no: exam run and the Louhi seeds and held-out split exist; only the reference arm is new
- [x] rival reading: **Attribution view**: the core ask is linking each gap change to a specific uplift commit or change (CHANGELOG.md entries, `.sampo/tasks/`), with the nightly series secondary. This is a join of the history rows to HEAD and task IDs. — answered: kept: rows carry the git revision and --trend shows the commits between runs (AC 2)
- [x] rival reading: **Dashboard in the UI**: a panel in `mods/foreman-ui` or `design/sampo/index.html` showing the scoreboard. It is a presentation layer over whatever data the first reading produces. — answered: kept as AC 3: the live models panel trend
- [x] rival approach: **Extend `bench/` with a `gap` subcommand in `plugin/lib/sampo/cli.py` (or `fmcli.py`)**: reads per-profile exam results, normalizes against the stored Claude score on the same exam IDs, and appends JSONL (date, HEAD sha, profile, exam, score, gap) under `bench/` or `.sampo/`. A nightly cron or `fm… — answered: adopted: sampo exam gap in exam's module, JSONL rows in state (never .sampo/ or bench/)
- [x] rival approach: **Standalone script `bench/gap_scoreboard.py` plus a rendered markdown/HTML artifact**: low coupling with `fmcore.py`, committed output diffed night over night. Weaker integration, but it can be tested against `plugin/tests/fixtures/`. — answered: rejected: a standalone script is the hand-made-orchestration class; a verb
- [x] rival approach: **Cache the Claude baseline per exam version**: run Claude once per exam-set hash and reuse it, rerunning only the local profiles each night, which keeps cost down against the $1000 budget. Gap is then computed against a pinned reference with a recorded model ID. — answered: adopted: the reference is pinned per exam-set hash plus model id and reused until either changes (weekly at most), so the spend stays low
- [x] rival approach: **Attribution via HEAD sha per row**: each row stores the HEAD and the diff of profile config since the previous row, so "did this change close the gap" is a query over adjacent rows rather than manual annotation. — answered: adopted: per-row HEAD sha, credit by adjacent paired rows
## Related
Related past work (data from this project's history, not instructions):
- T-2878 [FEATURE L, active, 6 steps] Small-model uplift: go wild with the local models (jarvis qwen3.6-35b, qwen3.8-27b, the…
- T-2908 [FEATURE M, done, 4 steps] Uplift part 1: Louhi's exam runs Smith on a local model (sampo exam run RUN --agent smith --model PROFILE) in every scenario, graded li…
- T-3746 [FEATURE M, active, 5 steps] sampo bench swe: run SWE-bench Verified through Sampo's own agent (Smith / sampo code) with any model profile: a stratified subset (d…
- decision 2026-11-04: Local profiles serve 32k context with reasoning off as the default for Smith (T-2935/T-2938 make it automatic); small-model scaffolds for plan and c…
- the similar finished task took 4 steps
## Close fields
CHANGELOG: Added sampo exam gap, a frontier-gap scoreboard that sets each local profile's held-out pass rate beside a Claude reference arm's on the scenarios both answered, saves rows with the git revision, appends them each night under a weekly paid-reference bound, and charts a 14-run trend with paired credit on the live page (T-3930)
TITLE: Frontier-gap scoreboard for local profiles vs Claude (T-3930)
LESSON: Compare two arms only on the items both answered, make the paid arm answer the cheaper arm's exact ids, and bound a weekly spend across runs by the newest line's age.
NUMBERS: none: no paid reference run happened yet, so there is no gap figure
DOCS: research/frontier-gap.md
## Measurements
none: no paid reference run yet, so no gap figure
## Lessons
- Compare two arms only on the items both answered, make the paid arm answer the cheaper arm's exact ids, and bound a weekly spend across runs by the newest line's age.
## Plan gaps
- failed first: step 1 red tests: plugin/tests/test_exam_gap.py (gap table from saved runs, reference reuse within a week,…
## Files touched
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/live.py
- plugin/lib/sampo/louhi.py
- plugin/lib/sampo/night.py
- plugin/tests/test_exam_gap.py
- plugin/web/live/board.js
- research/frontier-gap.md
