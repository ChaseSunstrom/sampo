---
id: T-4108
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-10T14:12:52Z
updated: 2026-12-04T00:56:12Z
builder: 2026-12-04T00:56:12Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# FEATURE: a live view of everything queued or running in the background: each job Claude…
## Raw request
> FEATURE: a live view of everything queued or running in the background: each job Claude started (re-scores like the Jeff exam, merge runs and their trains, publishes, post-merge test runs, CI watches, the JARVIS box's queued tasks), drawn on the Board as its own panel and in the chat pane: what it is and why, started, elapsed vs its typical time, a progress gauge from its own log (tests done of total, rows scored, train k of n), its last line, and the result when it ends; a job Claude starts by hand registers itself in the running-jobs journal (state/<project>/running/, T-3928) so it shows too. User 2026-11-10, verbatim: 'can we also add a task to see progress on things that you queued like that? visually? etc.?'
## Interpretation
Reading 1 (chosen): the pieces exist but are not joined. The live page already has a jobs panel (renderJobs in web/live/live.js fed by live.jobs, with elapsed, typical, ratio, last log line and a progress gauge from a progress file or jeff-train events), the running-jobs registry exists (jobsreg: sampo jobs add/end, and lane land/train/verify/precheck, check and task finish register themselves with a why), and sampo pulse prints a text view. What is missing is the join the request names: live.jobs only reads the process list, so a hand-registered job, a lane land/train/verify run, a task finish close or a post-merge test run never shows on the Board panel with its why; a registered job with a log gets no gauge (tests done of total, rows scored, train k of n); and an ended job's result is never drawn (jobprog.rows(ended=True) has no caller). Build that join in live.jobs plus the panel row, as one M task. Reading 2 (ruled out): redo the panel on the new kit (T-5167, boardspecs/jobs.py) and the chat pane/mod and terminal UI rows (T-4329 children T-5267..T-5274), and add new registrations for publishes, CI watches and the JARVIS box queue, because those are separate planned tasks whose kit (T-5164) is not on trunk and each registration is its own verb; this task makes any registered job show, so they plug in later by calling sampo jobs add.
## Assumptions (confidence)
## Acceptance criteria
- [ ] live.jobs(p) lists a job registered with sampo jobs add (alive pid, a log, a why) with kind manual, its why, since, elapsed and last = the log's last line, and lists a journal long job (lane land) once with its kind; a registry row whose pid is also in the process list appears once — verify with `python3 plugin/tests/run.py test_live_jobs_registry -k Merge`
- [ ] a registered job whose log tail reads like '412/1800 tests', '37 of 90 rows' or 'train 3 of 8' carries progress {done, total, unit}, a log with no count or a done above total carries none, and a secret-named or symlinked log is never read — verify with `python3 plugin/tests/run.py test_live_jobs_registry -k Gauge`
- [ ] live.jobs(p, ended=True) adds each registry job that ended in the last day with its result (the sampo jobs end text) and ended time, a gone one as gone, and the default call lists running rows only; the snapshot's jobs field stays running-only — verify with `python3 plugin/tests/run.py test_live_jobs_registry -k Ended`
- [ ] the Board jobs panel row draws a row's why under its name and, for an ended row, its result, text only through textContent, and the page still renders with no why or result — verify with `python3 plugin/tests/run.py test_live_jobs_registry -k Page`
- [ ] the existing jobs, registry, pulse and live-page suites stay green — verify with `python3 plugin/tests/run.py test_live test_jobsreg test_pulse test_jobprog test_live_page`
## Non-goals
## Approach (options → choice → why)
Option 1: in live.jobs, after the process-list rows, merge jobsreg.rows(p) (manual and journal entries) deduped by pid, mapped to the row shape (name, kind, pid, since iso, why, log), run them through jobprog.rows so elapsed, typical and last line come for free (the log from the registry entry), add a small log-gauge reader (the last 'N/M', 'N of M' or 'k of n' with a unit word in the log tail, none for a secret or non-regular log, shared with pulse's _tail rules) into progress, return ended registry rows when ended=True with their result, and have renderJobs draw the why under the name and the result on an ended row; likely outcome: every registered job shows on the Board panel and the gauge works for tests, rows and train steps, with no new verb. Option 2: use-what-exists: add the registry rows on the client by fetching a new /jobs endpoint beside the snapshot; likely outcome: a second poll, a second shape and a second dedupe, and the snapshot (which tests and the page read) would still lack the jobs. Option 3: do-less: only merge the manual and journal rows into live.jobs with no gauge or result; fails if: the request names a progress gauge from the job's own log and the result when it ends, and a bare row with no gauge repeats what ps shows. Option 4: also add registrations for publishes, CI watches and the JARVIS queue plus the chat pane; fails if: it spans the kit, the mod, the terminal and several verbs (more than one L task), and cannot pass one gate here. Choice 1 (75%): the smallest join that makes the stated feature true for every job that registers, testable offline with fixtures; the kit picture, chat pane rows and new registrations stay with T-5167, T-4329 and follow-up captures.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write plugin/tests/test_live_jobs_registry.py first (Merge, Gauge, Ended, Page classes over fixture registry entries, a temp log and a fake process list), red against today's live.jobs  <- CURRENT
2. [ ] In plugin/lib/sampo/live.py jobs(): merge jobsreg.rows by pid into the row shape, pass the registry log to jobprog so last line and typical come from it, add the log-gauge reader (a small function beside _file_progress, same safety rules as pulse._tail), and add ended registry rows for ended=True; keep the snapshot collector running-only
3. [ ] In plugin/web/live/live.js renderJobs: draw j.why under the name and an ended row's result, both through textContent; then run the five criteria and the regression suites, add a CHANGELOG line and note in docs that sampo jobs add is how a hand-started job shows on the Board
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_live_jobs_registry -k Merge` → ✗ exit 1 · run.py: no test matches test_live_jobs_registry with -k Merge [ran] [world c30dcdb9a4] (2026-12-03T19:07:12Z)
- (ac 2) `python3 plugin/tests/run.py test_live_jobs_registry -k Gauge` → ✗ exit 1 · run.py: no test matches test_live_jobs_registry with -k Gauge [ran] [world c30dcdb9a4] (2026-12-03T19:07:12Z)
- (ac 3) `python3 plugin/tests/run.py test_live_jobs_registry -k Ended` → ✗ exit 1 · run.py: no test matches test_live_jobs_registry with -k Ended [ran] [world c30dcdb9a4] (2026-12-03T19:07:12Z)
- (ac 4) `python3 plugin/tests/run.py test_live_jobs_registry -k Page` → ✗ exit 1 · run.py: no test matches test_live_jobs_registry with -k Page [ran] [world c30dcdb9a4] (2026-12-03T19:07:12Z)
- (ac 5) `python3 plugin/tests/run.py test_live test_jobsreg test_pulse test_jobprog test_live_page` → ✗ exit 124 · not run class: test_face_media.ReadmeLengths / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T19:07:12Z)
- (ac 1) `python3 plugin/tests/run.py test_live_jobs_registry -k Merge` → ✗ exit 1 · run.py: no test matches test_live_jobs_registry with -k Merge [ran] [world c30dcdb9a4] (2026-12-04T00:55:50Z)
- (ac 2) `python3 plugin/tests/run.py test_live_jobs_registry -k Gauge` → ✗ exit 1 · run.py: no test matches test_live_jobs_registry with -k Gauge [ran] [world c30dcdb9a4] (2026-12-04T00:55:50Z)
- (ac 3) `python3 plugin/tests/run.py test_live_jobs_registry -k Ended` → ✗ exit 1 · run.py: no test matches test_live_jobs_registry with -k Ended [ran] [world c30dcdb9a4] (2026-12-04T00:55:50Z)
- (ac 4) `python3 plugin/tests/run.py test_live_jobs_registry -k Page` → ✗ exit 1 · run.py: no test matches test_live_jobs_registry with -k Page [ran] [world c30dcdb9a4] (2026-12-04T00:55:50Z)
- (ac 5) `python3 plugin/tests/run.py test_live test_jobsreg test_pulse test_jobprog test_live_page` → ✗ exit 124 · not run class: test_readme_claims.ReadmeClaims / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-04T00:55:50Z)
## Log
- 2026-11-10T14:12:52Z created
- 2026-11-10T14:40:23Z steer audit T-4115: root R7 (18 steers, 11 repeats): the user polls 'is it done / where can I see it'; push a status (ETA, URL, screenshot) when an ask is older than 2 h, not only on request
- 2026-12-02T22:30:36Z reported again on 2026-11-19T17:36:30Z (K-143A5F, said 2x: visible progress of queued tasks) while open; the work goes on
- 2026-12-04T00:56:12Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4108.builder.md
## Follow-ups captured
