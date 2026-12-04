---
id: T-3490
type: FEATURE
tier: M
status: active
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-06T18:41:29Z
updated: 2026-12-04T01:08:46Z
builder: 2026-12-04T00:45:38Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_6d4234eb-e87-120
lane_branch: worktree-wf_6d4234eb-e87-120
base: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
base_tree: 241c7cf1b43de099d5a28e5842588c15fa7dbaed
predict_minutes: 43
predict_attempts: 1
plan0_at: 2026-12-04T01:00:37Z
plan0_scope: []
lane_started: 2026-12-04T01:00:55Z
---
# Awareness of the unlisted, not only performance (user 2026-11-06: 'genuinely everything…
## Raw request
> Awareness of the unlisted, not only performance (user 2026-11-06: 'genuinely everything unlisted too, and figuring it out all yourself'): (1) anomaly detection over all of Sampo's own telemetry, each signal against its own history, so a deviation nobody named still shows (event rates, refusals, durations, file counts, queue sizes, costs); (2) an hourly outside-eyes sweep (an agent or a local model reading repo, site, README, state, processes, CI) asking what the user would point out next, its findings filed, and its hit rate scored against the user's real later asks (T-3128's catches); (3) every user steer turned into a generalized check automatically (the miss ledger, T-3126), evaluated on history before it's kept
## Interpretation
Reading 1 (chosen): two parts are still missing. Part 1 is an anomaly detector over Sampo's own ledger telemetry: each signal (event rate per kind, refusals/guard blocks, durations, queue sizes, costs) is compared with its own trailing history, and a deviation nobody named is filed or shown. Part 2 is an hourly outside-eyes sweep that gathers repo, state, process and CI facts mechanically, asks what the user would point out next, files the findings, and scores its hit rate against later real asks (the existing predicted_catch events). Part 3 (steers turned into checks, evaluated on history) already exists: T-3126 miss ledger in selfaware.py, steer.from_history in steer.py, T-3128 boundary review; it is only wired in, not rebuilt. Reading 2 (ruled out): a new standalone daemon or multi-machine/organization service; the request is about Sampo's own telemetry and the existing hourly night tick, and nothing in the request or code calls for a new service. Reading 3 (ruled out): fixed thresholds per named signal, because the request says each signal against its own history so unnamed deviations show.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo anomalies lists a signal whose today's count is far outside its own trailing history (a test ledger with 30 days of about 10 refusals a day and 80 today flags it, a steady one does not) — verify with `python3 -m pytest plugin/tests/test_anomaly.py -q`
- [ ] the hourly night tick runs the anomaly scan and files a deviation as one deduped capture (source discovered), and a repeat in the same window files nothing — verify with `python3 -m pytest plugin/tests/test_anomaly.py -q -k tick`
- [ ] the outside-eyes sweep gathers facts from repo, state, processes and CI without a model, files findings with source predicted, and sampo misses reports its hit rate as caught findings over filed findings — verify with `python3 -m pytest plugin/tests/test_outside_eyes.py -q`
## Non-goals
## Approach (options → choice → why)
Option 1: a new plugin/lib/sampo/anomaly.py that reads c.ledger_events over a window, buckets counts per kind per day/hour, scores today against the trailing median and MAD (stdlib only, no model), and a sweep module that composes facts and optionally a local model; run both from night.tick. likely outcome: small, testable, cheap, runs hourly at zero paid tokens. Option 2: use-what-exists: extend doctor.py and measure.py with per-metric thresholds. likely outcome: only the named signals get covered, which is the exact gap the user named. Option 3: do-less: ship only the anomaly detector and skip the outside sweep and its scoring. fails if: part 2 and the hit-rate scoring are acceptance criteria and stay unbuilt. Option 4: ask a model to read the whole ledger each hour. fails if: it costs tokens every hour, has no baseline, and cannot be tested deterministically. Choice 1 (80%): a deterministic baseline detector plus a facts-first sweep whose model step is optional and local-only, scored by predicted_catch hits; it matches the repo's no-model-on-hot-path and cheap-first rules.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write plugin/tests/test_anomaly.py first (red): ledger fixture with a steady signal, a spiking signal, a new kind and a quiet window; then plugin/lib/sampo/anomaly.py scoring each kind against its own trailing median and MAD, with a minimum-history guard and the sampo anomalies verb in cli.py.
2. [ ] Wire the scan into night.tick (hourly, free) with capture_once dedupe, and show the top deviation in the Next line or status only when one exists; redact text and respect the sensitive flag.
3. [ ] Write plugin/tests/test_outside_eyes.py first (red), then plugin/lib/sampo/outsideeyes.py: facts-first hourly sweep (repo status, state sizes, processes, CI), an optional local-only model question, findings filed with source predicted, and the hit rate (predicted_catch over filed) added to selfaware.report and sampo misses; run the full gate with sampo check --affected.  <- CURRENT
## Resume here
<!-- auto -->
- 2026-12-04T01:04:50Z step 1/3: Write plugin/tests/test_anomaly.py first (red): ledger fixture with a steady signal, a spiking signal, a new kind and a quiet window; then plugin/lib/sampo/anomaly.py scoring each kind against its own trailing median and MAD, with a minimum-history guard and the sampo anomalies verb in cli.py.
- git: worktree-wf_6d4234eb-e87-120; 4 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/night.py, plugin/lib/sampo/anomaly.py, plugin/tests/test_anomaly.py
- touched since last checkpoint: plugin/tests/test_anomaly.py, plugin/lib/sampo/anomaly.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/night.py
## Docs impact
## Verification evidence
- (ac 1) `python3 -m pytest plugin/tests/test_anomaly.py -q` → ✗ exit 4 (never ran: no tests ran) · ERROR: file or directory not found: plugin/tests/test_anomaly.py / no tests ran in 0.00s [ran] [world c30dcdb9a4] (2026-12-03T19:01:20Z)
- (ac 2) `python3 -m pytest plugin/tests/test_anomaly.py -q -k tick` → ✗ exit 4 (never ran: no tests ran) · ERROR: file or directory not found: plugin/tests/test_anomaly.py / no tests ran in 0.00s [ran] [world c30dcdb9a4] (2026-12-03T19:01:20Z)
- (ac 3) `python3 -m pytest plugin/tests/test_outside_eyes.py -q` → ✗ exit 4 (never ran: no tests ran) · ERROR: file or directory not found: plugin/tests/test_outside_eyes.py / no tests ran in 0.00s [ran] [world c30dcdb9a4] (2026-12-03T19:01:20Z)
- (ac 1) `python3 -m pytest plugin/tests/test_anomaly.py -q` → ✗ exit 4 (never ran: no tests ran) · ERROR: file or directory not found: plugin/tests/test_anomaly.py / no tests ran in 0.00s [ran] [world c30dcdb9a4] (2026-12-04T00:45:10Z)
- (ac 2) `python3 -m pytest plugin/tests/test_anomaly.py -q -k tick` → ✗ exit 4 (never ran: no tests ran) · ERROR: file or directory not found: plugin/tests/test_anomaly.py / no tests ran in 0.01s [ran] [world c30dcdb9a4] (2026-12-04T00:45:10Z)
- (ac 3) `python3 -m pytest plugin/tests/test_outside_eyes.py -q` → ✗ exit 4 (never ran: no tests ran) · ERROR: file or directory not found: plugin/tests/test_outside_eyes.py / no tests ran in 0.00s [ran] [world c30dcdb9a4] (2026-12-04T00:45:10Z)
## Log
- 2026-11-06T18:41:29Z created
- 2026-12-04T00:45:38Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3490.builder.md
- 2026-12-04T01:00:37Z focused
- 2026-12-04T01:00:37Z predicted from its closes: 43 min, 1 attempt(s)
- 2026-12-04T01:00:50Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8369 [FIX M, done, 7 steps] Batch: Review findings left on T-6342 after it…; Review findings left on T-5732 after it…; Review findings left on T-63… — lesson: a guard …
- T-6833 [FIX L, done, 6 steps] Batch: Why did the concerns repeat pass not ca…; Why did the concerns repeat pass not ca…; Why did the concerns repeat … — lesson: a repeat…
- T-6814 [FEATURE L, blocked, 8 steps] Batch: `sampo card why-not "<task>" NAME` expl…; `sampo codemod rename` is symbol-aware …; A "wrap" card is a manifest …
- decision 2026-11-25: [check: python3 plugin/tests/run.py test_blocked_soon] T-5227: the review records each kept task's open waits; due() turns true at once on a new blo…
- similar finished tasks took 6–7 steps
