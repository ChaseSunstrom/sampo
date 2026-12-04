---
id: T-3956
type: FIX
tier: M
status: done
priority: normal
scope: [README.md, demo/figures/chart-closed-dark.svg, demo/figures/chart-closed-light.svg, demo/figures/chart-models-dark.svg, demo/figures/chart-models-light.svg, demo/figures/data.json, demo/live.cast, demo/readme_figures.py, demo/record_live.py, plugin/lib/sampo/scout.py, plugin/tests/test_readme.py, plugin/tests/test_readme_figures.py, CHANGELOG.md, plugin/tests/test_site_shell.py]
depends_on: []
source: user
created: 2026-11-08T17:18:41Z
updated: 2026-11-09T16:25:51Z
builder_model: haiku
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-08T17:25:22Z
plan0_scope: []
builder_returned: 2026-11-08T17:31:29Z
inferred_deps: [T-3245]
inferred_why: T-3245: named in its request
group: README visuals and screenshot recording
recoveries: [red_after_merge@2026-11-09T06:18:43Z]
base: 5db3025c361a0416a142edeb0f1cb5ceca33c92c
base_tree: 158353ff858e6f0b08279a83b2717a75c1b9f448
verified: strong
unproven: [docs]
lane_stop: merged 2026-11-09T16:19:14Z
lane_stop_tip: 19d1c80c0c4cc1e62755085d26bb2884e61d3513
lane_verified: 5ae3cf3109ad05986eab7459f971923f2081b858
---
# README review fixes (T-3245 part 3): stale Foreman titles, tested-on version tied to the recording, plain model names, hooks chart visible, hook-time claim matches its chart, --refresh named errors, data window ends yesterday, figures command documented, dead params
## Raw request
> README review fixes (T-3245 part 3): stale Foreman titles, tested-on version tied to the recording, plain model names, hooks chart visible, hook-time claim matches its chart, --refresh named errors, data window ends yesterday, figures command documented, dead params
## Interpretation
Reading 1: fix every finding of T-3245's Opus review (research T-3245 review, 2026-11-08) in place: the README and its generator get the nits fixed and the one claim that contradicts its chart corrected, so T-3245 can close.
Reading 2 (ruled out): re-record the video too (new cast with today's mod). Not chosen: the recording is v2.1.319 from today; only its header title is stale, which a header rewrite fixes without a model turn.
## Assumptions (confidence)
## Acceptance criteria
- [x] demo/live.cast's header title and demo/record_live.py's prose say Sampo (paths like mods/foreman-ui stay) — verify with `! head -1 demo/live.cast | grep -q Foreman`
- [x] README's 'tested on' Claude Code version equals the version in demo/live.cast's header, and test_readme fails when they differ — verify with `python3 plugin/tests/run.py test_readme test_readme_figures`
- [x] every models-chart backend has a plain name (no raw ids like kev:4b-q8_0), the hooks chart shows outside <details>, README's hook-time sentence matches the chart (p95 or median named) — verify with `python3 plugin/tests/run.py test_readme_figures`
- [x] readme_figures.py --refresh exits 1 naming the failure on empty points, no backend at n>=500 or a failed bench (a test each), the per-day window ends yesterday, unused params root/th dropped — verify with `python3 plugin/tests/run.py test_readme_figures`
- [x] README's Development section names python3 demo/readme_figures.py [--check|--refresh]; all figures current — verify with `python3 demo/readme_figures.py --check`
## Non-goals
## Approach (options → choice → why)
1. Do less: edit README text only (version, 20 ms sentence, Development line) and leave the generator's nits. Fails if: the version drifts again on the next recording and --refresh still tracebacks on empty data. Likely outcome: T-3245 closes with two known defects left.
2. Use what exists: fix each finding where it lives (record_live.py's title and prose, the cast header line, readme_figures.py's NAMES, guards and window, README), tie the tested-on version to the cast header with one assertion in the existing test_readme, regenerate with readme_figures.py --refresh. Fails if: --refresh needs the live bench or ledger and the numbers shift; then the regenerated figures are the new truth and the README text follows them. Likely outcome: all five criteria pass in ~80 lines over 4 files plus regenerated figures.
3. Re-record the video with record_live.py (a real model turn) so the cast is born with the new title. Fails if: the recording costs a model turn and minutes for a one-word header change. Likely outcome: same result, slower and costlier.
Choice 2 (85%): every finding fixed at its source, one drift check added, no model turn.
## Risks and rollback
## Execution prompt
## Steps
1. [x] tests first: version tie, plain names, refresh errors, window end
2. [x] fix readme_figures.py, record_live.py, live.cast header, README text; regenerate figures
## Resume here
## Docs impact
README.md (hooks section, tested-on version, Development command block)
## Verification evidence
- (audit intent) `read c1fb93707 against each finding of research T-3245-review: cast header and recorder say Sampo, tested-on 2.1.319 tied to the cast by test_readme.Recording (and scout's CC_TESTED), every models-chart backend a plain name, hooks chart unfolded and the 20 ms claim replaced by the p95 wording, --refresh RefreshError with a test per case, day window ends yesterday, dead params gone, Development names the figures command` → pass: test_readme test_scout test_readme_figures 28 OK (re-run by me in the lane), --check 24 figures current [tree cb2ac1283a5c] (2026-11-08T17:31:52Z)
- (audit edge) `regenerated only closed and models charts (hooks data kept: a bench on a loaded host is noise); a second --refresh rewrites the same figures; jeff-triage/jeff names are guesses` → pass with note: the two Sampo model labels are best-guess names [tree cb2ac1283a5c] (2026-11-08T17:31:52Z)
- (audit self) `read the T-3956 diff (README review fixes: cast title, tested-on tied to the recording, plain model names, hooks chart unfolded, named --refresh errors) and the new split of the Stays light paragraph into two paragraphs (250 and 160 chars); ReadmeShape green in the lane` → no issues [tree f5fe850ee1ac] (2026-11-08T18:45:49Z)
- (audit edge) `README limits after the split: visible words, prose words and longest line (ReadmeShape's three asserts) all pass; the hooks chart stays visible with its alt text` → no issues [tree f5fe850ee1ac] (2026-11-08T18:45:50Z)
- (ac 1) `! head -1 demo/live.cast | grep -q Foreman` → exit 0 · (no output) [ran] [tree eeb4603b0ff5] [world 3c28630d6b] (2026-11-09T06:23:39Z)
- (ac 2) `python3 plugin/tests/run.py test_readme test_readme_figures` → exit 0 · Ran 11 tests in 54.9s (3 jobs, 16 at a time; slowest: Plan 1s, Tables 0s, ReadmeDiagrams 0s; cpu 5.2 s); 28 more green in the cache / OK [ran] [tree eeb4603b0ff5] [world 3c28630d6b] (2026-11-09T06:24:34Z)
- (ac 3) `python3 plugin/tests/run.py test_readme_figures` → exit 0 · Ran 0 tests in 2.7s (0 jobs, 16 at a time; slowest: ; cpu 2.2 s); 16 more green in the cache / OK [ran] [tree eeb4603b0ff5] [world 3c28630d6b] (2026-11-09T06:24:37Z)
- (ac 4) `python3 plugin/tests/run.py test_readme_figures` → exit 0 · Ran 4 tests in 6.2s (1 jobs, 16 at a time; slowest: Refresh 0s; cpu 3.8 s); 12 more green in the cache / OK [ran] [tree eeb4603b0ff5] [world 3c28630d6b] (2026-11-09T06:24:44Z)
- (step 1) `python3 plugin/tests/run.py test_readme test_readme_figures` → exit 0 · Ran 2 tests in 118.2s (2 jobs, 16 at a time; slowest: Rendered 88s, Charts 0s; cpu 82.4 s); 37 more green in the cache / OK [ran] [tree eeb4603b0ff5] [world 3c28630d6b] (2026-11-09T06:26:43Z)
- (ac 5) `python3 demo/readme_figures.py --check` → exit 0 · all 24 figures are current [ran] [tree eeb4603b0ff5] [world 3c28630d6b] (2026-11-09T06:26:44Z)
- (step 2) `python3 plugin/tests/run.py test_readme test_readme_figures test_docs` → exit 0 · Ran 26 tests in 60.6s (17 jobs, 16 at a time; slowest: Diagram.test_both_pass_works_check_rendered 5s, Check 1s, TaskLifecycle 1s; cpu 14.5 s); 132 more green in the cache / OK [ran] [tree eeb4603b0ff5] [world 3c28630d6b] (2026-11-09T06:27:45Z)
- `python3 plugin/tests/run.py test_readme test_readme_figures` → ✗ exit 1 · Ran 27 tests in 131.4s (10 jobs, 16 at a time; slowest: Rendered 102s, Diagram 8s, Routing 1s; cpu 94.5 s); 12 more green in the cache / FAILED (3 classes: test_readme_figures.Refresh, test_readme.Rec (start tree + this task's tests) [ran] [tree eeb4603b0ff5] [world 3c28630d6b] (2026-11-09T06:32:12Z)
- `python3 plugin/tests/run.py test_readme test_readme_figures` → exit 0 · Ran 4 tests in 134.3s (2 jobs, 16 at a time; slowest: Rendered 83s, ReadmeDiagrams 0s; cpu 82.6 s); 35 more green in the cache / OK [ran] [tree eeb4603b0ff5] [world 3c28630d6b] (2026-11-09T06:32:12Z)
- (ac 1) `! head -1 demo/live.cast | grep -q Foreman` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T06:23:39Z [ran] [tree eeb4603b0ff5] [world 3c28630d6b] (2026-11-09T06:32:42Z)
- (ac 2) `python3 plugin/tests/run.py test_readme test_readme_figures` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T06:32:12Z [ran] [tree eeb4603b0ff5] [world 3c28630d6b] (2026-11-09T06:32:42Z)
- (ac 3) `python3 plugin/tests/run.py test_readme_figures` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T06:24:44Z [ran] [tree eeb4603b0ff5] [world 3c28630d6b] (2026-11-09T06:32:42Z)
- (ac 4) `python3 plugin/tests/run.py test_readme_figures` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T06:24:44Z [ran] [tree eeb4603b0ff5] [world 3c28630d6b] (2026-11-09T06:32:42Z)
- (ac 5) `python3 demo/readme_figures.py --check` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T06:26:44Z [ran] [tree eeb4603b0ff5] [world 3c28630d6b] (2026-11-09T06:32:42Z)
- (audit intent) `self: read the record_live.py, readme_figures.py, README and cast diff on today's tree after merging build's T-4008 re-recording: the cast header says Sampo in Claude Code (the recorder writes that title; build's newer recording was kept and retitled); readme_figures.py raises a named RefreshError, printed with exit 1, for a failed git call, a repo with no commits, a failed or empty hook bench and a model chart with no backend at n of 500 or more; chart names map raw ids (kev:4b-q8_0 and the like) to plain names; the unused th and root params are gone; README's long lines pass ReadmeShape's 300-character rule on today's tree` → the review asked for a Sampo-titled cast, a tested-on version tied to the recording, plain chart names, a visible hooks chart and named refresh errors; each has a check (test_readme, test_readme_figures, --check), and the merge kept build's newer recording rather than the lane's older one [tree eeb4603b0ff5] (2026-11-09T06:32:42Z)
- (audit edge) `self: read the record_live.py, readme_figures.py, README and cast diff on today's tree after merging build's T-4008 re-recording: the cast header says Sampo in Claude Code (the recorder writes that title; build's newer recording was kept and retitled); readme_figures.py raises a named RefreshError, printed with exit 1, for a failed git call, a repo with no commits, a failed or empty hook bench and a model chart with no backend at n of 500 or more; chart names map raw ids (kev:4b-q8_0 and the like) to plain names; the unused th and root params are gone; README's long lines pass ReadmeShape's 300-character rule on today's tree` → no commits, a bench that prints no JSON or exits non-zero, a chart id missing from NAMES (shown raw, test fails), the cast header with another title (test_readme fails), a merge that brings a newer recording (retitled here) [tree eeb4603b0ff5] (2026-11-09T06:32:42Z)
- (audit intent) `self: read the record_live.py, readme_figures.py, README, cast and site test diff on today's tree after merging build's T-4008 re-recording: the cast header says Sampo in Claude Code (the recorder writes that title; build's newer recording was kept and retitled); readme_figures.py raises a named RefreshError, printed with exit 1, for a failed git call, a repo with no commits, a failed or empty hook bench and a model chart with no backend at n of 500 or more; chart names map raw ids to plain names; the unused th and root params are gone; Stays light leads in bold outside a details block so its chart shows, and test_site_shell now reads such a lead-in as a feature name` → the review asked for a Sampo-titled cast, a tested-on version tied to the recording, plain chart names, a visible hooks chart and named refresh errors; each has a check (test_readme, test_readme_figures, --check, test_site_shell), and the merge kept build's newer recording rather than the lane's older one [tree eba7b673f627] (2026-11-09T07:04:58Z)
- (audit edge) `self: read the record_live.py, readme_figures.py, README, cast and site test diff on today's tree after merging build's T-4008 re-recording: the cast header says Sampo in Claude Code (the recorder writes that title; build's newer recording was kept and retitled); readme_figures.py raises a named RefreshError, printed with exit 1, for a failed git call, a repo with no commits, a failed or empty hook bench and a model chart with no backend at n of 500 or more; chart names map raw ids to plain names; the unused th and root params are gone; Stays light leads in bold outside a details block so its chart shows, and test_site_shell now reads such a lead-in as a feature name` → no commits, a bench that prints no JSON or exits non-zero, a chart id missing from NAMES, the cast header with another title, a merge that brings a newer recording (retitled here), a feature written as a bold lead-in rather than a summary (now read) [tree eba7b673f627] (2026-11-09T07:04:58Z)
## Log
- 2026-11-08T17:18:41Z created
- 2026-11-08T17:25:08Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3956.builder.md
- 2026-11-08T17:25:22Z focused
- 2026-11-08T17:25:22Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-08T17:31:29Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-08T18:26:51Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 376 affected test module(s), failing test_docs.ReadmeShape; blamed: bisection, 3 probe(s) of only test_docs.ReadmeShape
      File "/tmp/sampo-train-cgre1ykl/plugin/tests/test_docs.py", line 1079, in test_the_readme_is_scannable_not_a_wall_of_text
        self.assertLessEqual(len(longest), 300, f"split this paragraph or table row: {longest[:80]}…")
        ~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 418 not less than or equal to 300 : split this paragraph or table row: **Stays light.** Only the Ward (on tool calls that can change something) and the…
    
    ----------------------------------------------------------------------
    Ran 2 tests in 0.010s
    
    FAILED (failures=1)
    
      failed class: test_docs.ReadmeShape
    
    Ran 7647 tests in 372.5s (1841 jobs, 16 at a time; slowest: JudgmentKinds 70s, Rendered 66s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 51s; cpu 3591.3 s); 75 more green in the cache
    
    FAILED (1 classes: test_docs.ReadmeShape)
- 2026-11-08T18:44:51Z focused
- 2026-11-08T18:45:40Z train 4 left it out: unfolding Stays light made a 418-char visible line (test_docs.ReadmeShape, 300 max); split it in two paragraphs, ReadmeShape green in the lane
- 2026-11-08T19:54:49Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 376 affected test module(s), failing test_docs.ReadmeShape; blamed: bisection, 3 probe(s) of only test_docs.ReadmeShape
      File "/tmp/sampo-train-cgre1ykl/plugin/tests/test_docs.py", line 1079, in test_the_readme_is_scannable_not_a_wa…
- 2026-11-09T06:18:43Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a10f856b5910ec940 removed, work kept on worktree-agent-a10f856b5910ec940 — recovery 1 of 2: red after merge
- 2026-11-09T06:18:44Z lane: ~/.claude/foreman.lanes/T-3956 on foreman/T-3956
- 2026-11-09T06:18:47Z focused
- 2026-11-09T06:23:38Z set scope=['README.md', 'demo/figures/chart-closed-dark.svg', 'demo/figures/chart-closed-light.svg', 'demo/figures/chart-models-dark.svg', 'demo/figures/chart-models-light.svg', 'demo/figures/data.json', 'demo/live.cast', 'demo/readme_figures.py', 'demo/record_live.py', 'plugin/lib/sampo/scout.py', 'plugin/tests/test_readme.py', 'plugin/tests/test_readme_figures.py', 'CHANGELOG.md']
- 2026-11-09T07:04:52Z set scope=['README.md', 'demo/figures/chart-closed-dark.svg', 'demo/figures/chart-closed-light.svg', 'demo/figures/chart-models-dark.svg', 'demo/figures/chart-models-light.svg', 'demo/figures/data.json', 'demo/live.cast', 'demo/readme_figures.py', 'demo/record_live.py', 'plugin/lib/sampo/scout.py', 'plugin/tests/test_readme.py', 'plugin/tests/test_readme_figures.py', 'CHANGELOG.md', 'plugin/tests/test_site_shell.py']
- 2026-11-09T07:04:53Z scope: test_site_shell reads README's feature names; Stays light left its details block so the hooks chart shows
- 2026-11-09T07:32:37Z done
- 2026-11-09T07:32:45Z committed 19d1c80c0 (1 file)
- 2026-11-09T08:12:42Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 389 affected test module(s), failing test_readme_figures.Refresh, test_spar.Mutate; blamed: the failure output names demo/readme_figures.py
        self.assertIn("500", got.stderr)
        ~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^
    AssertionError: '500' not found in 'Traceback (most recent call last):\n  File "/tmp/sampo-train-t3sfpc1p/demo/readme_figures.py", line 588, in <module>\n    sys.exit(main())\n             ~~~~^^\n  File "/tmp/sampo-train-t3sfpc1p/demo/readme_figures.py", line 543, in main\n    data = refresh(a.root, data, a.refresh)\n  File "/tmp/sampo-train-t3sfpc1p/demo/readme_figures.py", line 506, in refresh\n    c = charts[name] = how[name]()\n                       ~~~~~~~~~^^\n  File "/tmp/sampo-train-t3sfpc1p/demo/readme_figures.py", line 503, in <lambda>\n    "hooks": lambda: measure_hooks(root), "models": lambda: measure_models(root)}\n                                                            ~~~~~~~~~~~~~~^^^^^^\n  File "/tmp/sampo-train-t3sfpc1p/demo/readme_figures.py", line 471, in measure_models\n    from sampo import core  # T-3064: the bench rows live in the project\'s state, not the repo\n    ^^^^^^^^^^^^^^^^^^^^^^\nModuleNotFoundError: No module named \'sampo\'\n'
    
    ----------------------------------------------------------------------
    Ran 4 tests in 0.238s
    
    FAILED (failures=1)
    
      failed class: test_spar.Mutate
      failed class: test_readme_figures.Refresh
    
    Ran 7870 tests in 342.8s (1878 jobs, 16 at a time; slowest: Rendered 70s, JudgmentKinds 69s, Ship 40s; cpu 3541.5 s); 89 more green in the cache
    
    FAILED (2 classes: test_spar.Mutate, test_readme_figures.Refresh)
- 2026-11-09T08:36:55Z steer: left out of train 5 (test_readme_figures.Refresh): build's T-3064 moved the bench to state via core.bench_path, which needs sampo importable and a project; measure_models now takes Sampo from its own repo and reads the root copy for a non-project root; test_readme_figures, test_readme, test_spar green on build
- 2026-11-09T09:30:59Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 389 affected test module(s), failing test_readme_figures.Refresh, test_spar.Mutate; blamed: the failure output names demo/readme_figures.py
        self.assertIn("500", got.stderr)
        ~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^
    AssertionEr…
- 2026-11-09T16:19:14Z merged foreman/T-3956 in merge train
- 2026-11-09T16:19:17Z lane removed: ~/.claude/foreman.lanes/T-3956
- 2026-11-09T16:25:51Z verified: the full suite is green on d94739fbc, which contains 5ae3cf310
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-3245-review: Verdict:** approve with nits. All five criteria are met or substantially met. I found no high or critical issues; the main fix is the hook-time f…
- T-3247 [FEATURE M, done, 5 steps] README figures (T-3245 part 1): demo/readme_figures.py draws every README table and four real-data charts as light and dark SVGs in Sam…
- T-3245 [FEATURE L, planned, 6 steps] Completely update the README to the Sampo look with the charts and such; turn every…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- the similar finished task took 5 steps
## Close fields
CHANGELOG: README review fixes: the cast and recorder say Sampo, the tested-on Claude Code version is tied to the recording by a test, the models chart uses plain names, the hooks chart is no longer folded away, and `readme_figures.py --refresh` names its failures and ends the day window at yesterday (T-3956)
TITLE: README review fixes: Sampo cast title, tested-on tied to recording, plain chart names, named refresh errors (T-3956)
LESSON: A number or version stated in prose must be tied to its source by a test, and a generator's measure step must raise a named error rather than a traceback.
NUMBERS: none: copy, chart-label and error-handling fixes, nothing performance-related
DOCS: README.md (hooks section, tested-on version, Development command block)
## Why not caught
no test tied the README's tested-on version or the cast title to the recording, and the refresh had no failure tests; test_readme and test_readme_figures now do; the red after merge was ReadmeShape on a review fix that unfolded a paragraph after the builder's README checks ran
## Measurements
none: copy, chart-label and error-handling fixes, nothing performance-related
## Lessons
- A number or version stated in prose must be tied to its source by a test, and a generator's measure step must raise a named error rather than a traceback.
## Files touched
- README.md
- demo/figures/chart-closed-dark.svg
- demo/figures/chart-closed-light.svg
- demo/figures/chart-models-dark.svg
- demo/figures/chart-models-light.svg
- demo/figures/data.json
- demo/live.cast
- demo/readme_figures.py
- demo/record_live.py
- plugin/lib/sampo/scout.py
- plugin/tests/test_readme.py
- plugin/tests/test_readme_figures.py
- plugin/tests/test_site_shell.py
