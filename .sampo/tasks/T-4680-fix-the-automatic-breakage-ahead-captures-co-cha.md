---
id: T-4680
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T00:43:30Z
updated: 2026-11-16T08:37:52Z
builder_model: haiku
base: cf3319e7150b2b6d8c04b8ef8de6de2643bd4970
base_tree: 771026a2b0521fd11e43ba01d3daf24a0289fd5c
predict_minutes: 74
predict_attempts: 1
plan0_at: 2026-11-15T06:23:31Z
plan0_scope: []
builder_returned: 2026-11-15T07:55:42Z
lane_stop: merged 2026-11-15T10:05:00Z
lane_verified: 7d0e6b68a08068f59d2b1e4bd601e1cd7f3c3fb9
verified: strong
unproven: [meaning]
---
# FIX: the automatic 'breakage ahead' captures (co-change and canned-date alarms) cost…
## Raw request
> FIX: the automatic 'breakage ahead' captures (co-change and canned-date alarms) cost another machine's session six false tasks on 2026-11-14, each dropped by hand after a check (a test-only commit flagged for not touching its adapter; a change flagged for not touching a claims register that has no claim about it; three flagged for canned test dates never compared with the clock): before one is captured, its own probe must show the claimed link (the co-changed file has a claim or call the diff affects; the date is read against the clock), and a dropped alarm's reason must lower that rule's rate
## Interpretation
Reading 1 (chosen): Sampo files tasks by itself when a landed change looks like 'breakage ahead' (find the capturer: grep for the co-change alarm and the canned-date alarm that create tasks with a breakage-ahead title or source; likely in the foresight/selfcheck/sentinel code run at close or landed). On 2026-11-14 a session on another machine got six such tasks, all false, each dropped by hand after a manual check: (1) a test-only commit flagged because its usual co-changed adapter file was not touched; (2) a change flagged for not touching a claims register that holds no claim about it; (3) three flagged for canned dates in tests that are never compared with the clock. Wanted, two things. (a) Before an alarm becomes a task, its own probe must show the claimed link from the code, not from co-change history alone: for a co-change alarm, the untouched file must actually refer to something the diff changed (a name the diff adds, removes or renames that the untouched file calls, imports or names in a claim: read both files); a test-only diff never raises it. For a canned-date alarm, the date must reach a comparison with the present time (the test or the code under it reads the clock: time.time, datetime.now/today/utcnow, date.today, a now() helper, or a frozen-clock fixture absent) on a path from that literal; a date that is only data compared with other fixed data never raises it. An alarm whose probe cannot show the link is not captured (it may be logged). (b) When such a task is dropped with a reason, that drop is counted against the rule that raised it, and a rule whose recent captures were mostly dropped raises fewer (its threshold rises or it goes to log-only until one is confirmed): find how drops are recorded and whether rules already carry a yield figure (grep for precision, yield, rate near the capturer; foresight part A books dropped rows) and use that. Reading 2 (ruled out): switch the alarms off; a real one is the point of them. Reading 3 (ruled out): a list of file names or words to ignore; the next false one has another name, and meaning is never read from a word list.
## Assumptions (confidence)
## Acceptance criteria
- [x] a breakage-ahead alarm becomes a task only when its probe shows the link in the code (the three false shapes raise none, the true shapes still do), and dropped captures lower their rule's rate until one is confirmed — verify with `python3 plugin/tests/run.py test_breakage_probe`
## Non-goals
No removal of the alarms; no list of ignored file names or words; no model call on the close path; the rules file is not touched.
## Approach (options → choice → why)
1) use what exists: the alarm code, the map's co-change pairs, the AST helpers the suite hygiene and guard code already use for reading python, and the booking of dropped rows. Measure: failing tests first, one per false case above built as a small scratch repo (a test-only diff; a diff with an untouched register that names nothing in it; a canned date only compared with fixed data), each asserting no capture; and one true case per rule that still captures (an untouched caller of a renamed function; a canned date compared with the clock that will pass its date). Then a test that two dropped captures of one rule lower what it raises next and a confirmed one restores it. Likely outcome: under 150 lines; fails if: the alarms are raised from a model's text, not a rule (then the probe is the gate on that text: same tests). 2) only (a). Likely outcome: the six false ones gone; fails if: a new false pattern keeps firing at full rate. 3) do less: label such tasks 'unverified' in their title. fails if: sessions still spend a check on each. Choice 1 (80%).
## Risks and rollback
Risk: a real breakage is not captured because the link is indirect (kept visible: an uncaptured alarm is logged with why its probe did not show the link, and sampo next or the digest can count them). Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] find the capturer; failing tests (three false shapes, two true, the rate); the probes; the rate; uncaptured alarms logged with why; map note
## Resume here
<!-- auto -->
- 2026-11-15T06:28:25Z step 1/1: find the capturer; failing tests (three false shapes, two true, the rate); the probes; the rate; uncaptured alarms logged with why; map note
- git: worktree-agent-a8369c87c6e54c607; 2 uncommitted: plugin/lib/sampo/foresight.py, plugin/tests/test_breakage_probe.py
- touched since last checkpoint: plugin/tests/test_breakage_probe.py, plugin/lib/sampo/foresight.py
## Docs impact
docs/map/files-lib-2.md (breakage_tick entry)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_breakage_probe` → ✗ exit 1 · Ran 10 tests in 8.4s (1 jobs, 8 at a time; slowest: BreakageProbe 2s; cpu 5.7 s) / FAILED (1 classes: test_breakage_probe.BreakageProbe) [ran] [tree 095dcfef71fb] [world c30dcdb9a4] (2026-11-15T06:27:14Z)
- (ac 1) `python3 plugin/tests/run.py test_breakage_probe` → ✗ exit 1 · Ran 10 tests in 2.8s (1 jobs, 8 at a time; slowest: BreakageProbe 1s; cpu 2.5 s) / FAILED (1 classes: test_breakage_probe.BreakageProbe) [ran] [tree 9bacf5f836d1] [world c30dcdb9a4] (2026-11-15T06:28:25Z)
- (ac 1) `python3 plugin/tests/run.py test_breakage_probe` → exit 0 · Ran 10 tests in 5.1s (1 jobs, 8 at a time; slowest: BreakageProbe 1s; cpu 4.6 s) / OK [ran] [tree 2a6b40622b84] [world c30dcdb9a4] (2026-11-15T06:29:08Z)
- (step 1) `python3 plugin/tests/run.py test_breakage_probe` → exit 0 · Ran 10 tests in 5.1s (1 jobs, 8 at a time; slowest: BreakageProbe 1s; cpu 4.6 s) / OK [ran] [tree 2a6b40622b84] [world c30dcdb9a4] (2026-11-15T06:29:08Z)
- (step 1) `python3 plugin/tests/run.py test_breakage_probe` → exit 0 · Ran 0 tests in 8.3s (0 jobs, 8 at a time; slowest: ; cpu 3.1 s); 10 more green in the cache / OK [ran] [tree 86bfc8ceb26c] [world c30dcdb9a4] (2026-11-15T06:33:24Z)
- (audit self) `read _rate_cap and the diff's shape in 1d1ca6ba3 (foresight.py +265, new test module of 10 tests); the probes' bodies not read line by line` → the rate rule counts a rule's dropped captures since its last confirmed one and lowers its daily cap to log-only, with one probation capture after 7 days; builder reports the three false shapes raise none and two true shapes still file; I ran none of its tests [tree a481cde19b1d] (2026-11-15T08:02:58Z)
- (audit edge) `what can still go wrong` → a data file no code names is still raised (kept for the exam's planted case); non-Python code is judged by a clock-call pattern only; whether a drop was 'mistaken' is read from the task log's wording (_SLIP), a word reading to replace with a recorded field; nothing has run against the other machine's six real false tasks [tree a481cde19b1d] (2026-11-15T08:02:59Z)
- (ac 1) `python3 plugin/tests/run.py test_breakage_probe` → exit 0 · Ran 0 tests in 4.4s (0 jobs, 8 at a time; slowest: ; cpu 2.9 s); 10 more green in the cache / OK [ran] [tree 5067186ab07f] [world c30dcdb9a4] (2026-11-15T10:32:41Z)
- (audit intent) `self: read the merged diff of foresight.py: date links, the co-change link read from the two file versions, a rate cap on captures, breakage_tick; the train's gate passed with it merged` → the ask was that automatic breakage-ahead captures stop filing false tasks; a capture now needs a link the code shows (a changed definition the other file uses, or a date in reach) and is capped per day [tree 5067186ab07f] (2026-11-15T10:32:41Z)
- (audit edge) `self: read the merged diff of foresight.py: date links, the co-change link read from the two file versions, a rate cap on captures, breakage_tick; the train's gate passed with it merged` → a blank line in the co-change read no longer pairs unrelated files (the bug the builder found and fixed) [tree 5067186ab07f] (2026-11-15T10:32:41Z)
- (audit adversary) `self: read the merged diff of foresight.py: date links, the co-change link read from the two file versions, a rate cap on captures, breakage_tick; the train's gate passed with it merged` → read the calls flagged sensitive: the only inputs to git are this repo's own commit ids and tracked file names, passed as separate arguments with no shell, each after 'sha:' so a name cannot be read as an option; nothing is fetched from a network; captures are capped so a noisy history cannot flood the inbox [tree 5067186ab07f] (2026-11-15T10:32:41Z)
## Log
- 2026-11-15T00:43:30Z created
- 2026-11-15T04:39:12Z planned: it has criteria and steps
- 2026-11-15T06:23:12Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4680.builder.md
- 2026-11-15T06:23:31Z focused
- 2026-11-15T06:23:31Z predicted from its closes: 74 min, 1 attempt(s)
- 2026-11-15T07:55:42Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-15T10:05:00Z merged worktree-agent-a8369c87c6e54c607 in merge train
- 2026-11-15T10:09:20Z verified: the full suite is green on 7d0e6b68a, which contains 7d0e6b68a
- 2026-11-15T10:09:59Z land: close refused: T-4680 not finished, nothing ran:; audit missing: --lens 'intent: <result>'; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: fetch(); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (security-sensitive: fetch(); record it in this close: --lens "adversary: <what you tried… @ e2def675f36e 1d1ca6ba3 abd2340552af
- 2026-11-15T10:33:02Z done
- 2026-11-16T08:37:52Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a8369c87c6e54c607
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- T-4185 [FEATURE L, planned, 4 steps] STEER 2026-11-10 (verbatim): 'and its not just those things either, i want the AI to…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- similar finished tasks took 3–4 steps
## Close fields
CHANGELOG: A breakage-ahead alarm now becomes a task only when its probe finds the link in the code (a clock comparison for a date, a changed name the partner refers to for a co-change), a refused alarm is logged with its reason, and a rule whose captures were dropped raises fewer until one is confirmed (T-4680).
TITLE: Breakage-ahead alarms file only with a code probe; drops lower the rate (T-4680)
LESSON: A predictor that files tasks needs a cheap probe that reads the code for the claimed link and a feedback rate from its own drops, or each false shape costs a manual drop.
NUMBERS: none: behaviour change, measured by the three false shapes now raising 0 tasks in the new test module.
DOCS: docs/map/files-lib-2.md (breakage_tick entry)
WHY-NOT-CAUGHT: none: the detectors were scored only after filing, and no test built the false shapes (a test-only commit, a register with no claim, a canned date never compared with the clock) until the 2026-11-14 drops.
## Measurements
none: behaviour change, measured by the three false shapes now raising 0 tasks in the new test module.
## Why not caught
none: the detectors were scored only after filing, and no test built the false shapes (a test-only commit, a register with no claim, a canned date never compared with the clock) until the 2026-11-14 drops.
## Lessons
- a predicted breakage is filed only with the link that would cause it, shown from the code
## Files touched
- plugin/tests/test_breakage_probe.py
- plugin/lib/sampo/foresight.py
- plugin/tests/test_foresight.py
- docs/map/files-lib-2.md
