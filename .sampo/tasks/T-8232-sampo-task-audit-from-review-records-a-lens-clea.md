---
id: T-8232
type: FIX
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/tests/test_audit.py]
depends_on: []
source: discovered
created: 2026-11-29T21:15:47Z
updated: 2026-12-03T05:35:00Z
asked: derived
builder_model: haiku
base: 33af694c8309a563bf370099a851daf954382d9b
base_tree: 0608cf726c1f75649a03abbdb37c2d9dd5f16550
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T21:36:14Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/tests/test_audit.py]
pilot_for: 2026-11-30T05:36:25Z
review_tree: ac6b4854b6b6
deferred_to: T-8238
deferred_tree: a42d60f4bc74
ptier: normal
ptier_why: claimed M; 4 files; 155 changed lines; no linked test for plugin/lib/sampo/lanes.py
pilot_outcome: exception
pilot_reason: changes needed: adversary, edge after 1 fix round (the fix session moved the lane branch (it has no git)); marked changes_asked, not accepted: sampo next names the relay
pilot_done_for: 2026-11-30T05:36:25Z
pilot_done_tip: 0dd7ceecd631391bc52427743c5a0ffdd83d1a09
pilot_done_at: 2026-11-30T05:41:56Z
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a95b798fb2d37f0bd
lane_branch: worktree-agent-a95b798fb2d37f0bd
pilot_inputs: 67497453f64460b3fc2beb7822d73401b40411a0ac39f98a4b7bbeb4f5db4b07
pilot_ok: [intent:0dd7ceecd631391bc52427743c5a0ffdd83d1a09]
pilot_exc_tip: 0dd7ceecd631391bc52427743c5a0ffdd83d1a09
pilot_exc_tries: 1
pilot_exc_code: c192014a5c17
pilot_exc_at: 2026-11-30T06:49:52Z
pilot_started: 1796016863
resolves: [uncommitted@2026-11-30T05:34:23Z, uncommitted@2026-11-30T05:35:05Z]
changes_asked: lane-pilot
changes_asked_at: 2026-11-30T05:38:37Z
changes_asked_tree: 412dcb8ce1e2
pilot_tip: 13bea544f4bdf2d4c677f77b06cf4fbe02e0d249
pilot_code: 726a5b58a5c8
resolve_reported: cap
parked_tip: 2b549d0bf3fb6c180a308ae8c40bcc6482310d7e
parked_for: T-9539
builder: 2026-12-03T05:35:00Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Sampo task audit --from-review records a lens clean when its findings are bullets like…
## Raw request
> FIX: sampo task audit --from-review records a lens clean when its findings are bullets like '- MEDIUM file:line: text' (no em-dash separators): _FINDING (lanes.py:4043) needs 'SEV — where — text', so a non-matching severity bullet counts as no finding, and a 'Verdict: changes needed' preamble is ignored. Fail closed: a bullet that opens with a severity word but doesn't parse, or a changes-needed verdict anywhere, keeps the lens unrecorded. Seen on T-8214 2026-11-29 (3 lenses recorded clean from a changes-needed report).
## Interpretation
Reading 1 (chosen): sampo task audit --from-review must fail closed and read the common shapes: a review whose bullets open with a severity word (HIGH, MEDIUM, LOW, NIT, CRITICAL) but do not parse, or whose preamble says 'changes needed' with no parsed finding, records that lens as changes needed with the raw line quoted, never clean; '- MEDIUM file:line: text' and '- **MEDIUM** — where — text' parse as findings. T-8214 was recorded clean despite two MEDIUM findings written '- MEDIUM file:line: text'. Reading 2 (ruled out): only make the reviewer prompt stricter about 'SEV — where — text'; ruled out because any drift still reads as clean, the fail-open is the defect.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a review with '- MEDIUM file:line: text' bullets, or a 'Verdict: changes needed' line and no parsed finding, never records a lens clean — verify with `python3 plugin/tests/run.py test_audit -k FromReview`
## Non-goals
## Approach (options → choice → why)
1) Widen _FINDING (lanes.py:4043) to the common shapes and fail closed on the rest: any line opening with a severity word that still does not parse, or a 'changes needed' verdict line, makes the lens changes needed with the raw line quoted. Fails if: a prose line starting with 'Low' is read as a finding. Likely outcome: severity words matched only in upper case at a bullet start. 2) use what exists: the reviewer's output contract (fm-reviewer prompt) already asks for 'SEV — where — text'; keep the parser and only add the fail-closed check. Fails if: drift keeps refusing real reviews. Likely outcome: half the fix; kept as part of option 1. 3) do less: refuse any review whose verdict line says changes needed while the parser finds nothing. Fails if: a review without a verdict line drifts. Likely outcome: covers T-8214's case only. Choice 1 (80%): read the common shapes, fail closed on any unparsed severity bullet or changes-needed verdict, test each shape.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py, plugin/tests/test_recover.py; past FIXes T-5444, T-5471, T-5472, T-5475, T-5906.
## Execution prompt
## Steps
1. [x] Test first: each shape ('- MEDIUM file:line: text', '- **MEDIUM** — where — text', 'MEDIUM: text', a changes-needed verdict with no bullets) against the parser; the em-dash shape still parses as before
2. [x] Widen _FINDING to the common shapes; an unparsed severity bullet or a changes-needed verdict fails closed with the line quoted
## Resume here
<!-- auto -->
- 2026-11-30T05:25:05Z steps 2/2 done
- git: worktree-agent-a95b798fb2d37f0bd; 2 uncommitted: plugin/lib/sampo/lanes.py, plugin/tests/test_audit.py
- touched since last checkpoint: .fm-scratch/time_stray.py, plugin/tests/test_audit.py, plugin/lib/sampo/lanes.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_audit -k FromReview` → ✗ exit 1 · Ran 19 tests in 19.5s (2 jobs, 16 at a time; slowest: FromReview 2s, FromReviewRows 0s; cpu 7.2 s; waited 12 s of 20 s wall for a slot (59%), 16 s summed over jobs) / FAILED (1 classes: test_audit.FromReviewRows) [ran] [tree 92ee019fd6eb] [world c30dcdb9a4] (2026-11-29T21:36:58Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k FromReview` → exit 0 · Ran 19 tests in 3.8s (2 jobs, 16 at a time; slowest: FromReview 2s, FromReviewRows 0s; cpu 2.9 s) / OK [ran] [tree b4135a1cafdb] [world c30dcdb9a4] (2026-11-29T21:37:41Z)
- (step 1) `python3 plugin/tests/run.py test_audit -k FromReview` → exit 0 · Ran 19 tests in 3.8s (2 jobs, 16 at a time; slowest: FromReview 2s, FromReviewRows 0s; cpu 2.9 s) / OK [ran] [tree b4135a1cafdb] [world c30dcdb9a4] (2026-11-29T21:37:41Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k FromReview` → exit 0 · Ran 21 tests in 3.3s (2 jobs, 16 at a time; slowest: FromReview 2s, FromReviewRows 0s; cpu 2.9 s) / OK [ran] [tree 27fb7fabb206] [world c30dcdb9a4] (2026-11-29T21:42:46Z)
- (step 2) `python3 plugin/tests/run.py test_audit -k FromReview` → exit 0 · Ran 21 tests in 3.3s (2 jobs, 16 at a time; slowest: FromReview 2s, FromReviewRows 0s; cpu 2.9 s) / OK [ran] [tree 27fb7fabb206] [world c30dcdb9a4] (2026-11-29T21:42:46Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k FromReview` → exit 0 · Ran 21 tests in 3.2s (2 jobs, 16 at a time; slowest: FromReview 2s, FromReviewRows 0s; cpu 2.8 s) / OK [ran] [tree 27fb7fabb206] [world c30dcdb9a4] (2026-11-29T21:44:55Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k FromReview` → exit 0 · Ran 21 tests in 3.9s (2 jobs, 16 at a time; slowest: FromReview 2s, FromReviewRows 0s; cpu 2.9 s) / OK [ran] [tree 27fb7fabb206435f92e30eaedc34e09ea20fa182] [world c30dcdb9a4] (2026-11-29T21:45:09Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a42d60f4bc74] (2026-11-29T21:51:22Z)
- (audit adversary) `fm audit run (findings deferred to T-8238)` → ok [tree a42d60f4bc74] (2026-11-29T21:51:22Z)
- (audit edge) `fm audit run (findings deferred to T-8238)` → ok [tree a42d60f4bc74] (2026-11-29T21:51:23Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k FromReview` → ✗ exit 1 · Ran 24 tests in 9.9s (2 jobs, 16 at a time; slowest: FromReview 3s, FromReviewRows 0s; cpu 7.7 s) / FAILED (1 classes: test_audit.FromReviewRows) [ran] [tree 3a21470cedf2] [world c30dcdb9a4] (2026-11-30T05:18:41Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k FromReview` → ✗ exit 1 · _STRAY = re.compile(r"^[\s>]*(?:[-*+]|\d+[.)])\s*(?:[^\w\s]{1,3}\s*)?" / r"(?:(?i:severity)\s*(?:[:—–-]\s*)?(?:[^\w\s]{1,3}\s*)?)?(?:#?\d+[.):]?\s*)?" [ran] [tree e054af163246] [world c30dcdb9a4] (2026-11-30T05:19:43Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k FromReview` → ✗ exit 1 · Ran 28 tests in 7.4s (2 jobs, 16 at a time; slowest: FromReview 2s, FromReviewRows 0s; cpu 3.1 s; waited 5 s of 7 s wall for a slot (69%), 6 s summed over jobs) / FAILED (1 classes: test_audit.FromReviewRows) [ran] [tree 1ea82b02d4ef] [world c30dcdb9a4] (2026-11-30T05:19:56Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k FromReview` → exit 0 · Ran 28 tests in 4.4s (2 jobs, 16 at a time; slowest: FromReview 2s, FromReviewRows 0s; cpu 3.0 s) / OK [ran] [tree 3f6b0f0d936a] [world c30dcdb9a4] (2026-11-30T05:20:10Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k FromReview` → exit 0 · Ran 28 tests in 3.6s (2 jobs, 16 at a time; slowest: FromReview 2s, FromReviewRows 0s; cpu 3.1 s) / OK [ran] [tree d3076770c64b] [world c30dcdb9a4] (2026-11-30T05:21:24Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k FromReview` → exit 0 · Ran 28 tests in 3.6s (2 jobs, 16 at a time; slowest: FromReview 2s, FromReviewRows 0s; cpu 3.0 s) / OK [ran] [tree da44f9bd8dcc] [world c30dcdb9a4] (2026-11-30T05:24:51Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k FromReview` → exit 0 · Ran 28 tests in 3.4s (2 jobs, 16 at a time; slowest: FromReview 2s, FromReviewRows 0s; cpu 3.0 s) / OK [ran] [tree f952fe75323a] [world c30dcdb9a4] (2026-11-30T05:25:42Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k FromReview` → exit 0 · Ran 28 tests in 8.7s (2 jobs, 16 at a time; slowest: FromReview 5s, FromReviewRows 0s; cpu 3.2 s) / OK [ran] [tree f952fe75323a86dfc876a3da176511c596ef2d81] [world c30dcdb9a4] (2026-11-30T05:29:33Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f952fe75323a] (2026-11-30T05:31:23Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree f952fe75323a] (2026-11-30T05:32:00Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k FromReview` → exit 0 · Ran 31 tests in 38.4s (2 jobs, 16 at a time; slowest: FromReview 22s, FromReviewRows 2s; cpu 14.3 s) / OK [ran] [tree d21725de1334031f3156fa1679afcee0c4118b4a] [world c30dcdb9a4] (2026-11-30T05:37:07Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k FromReview` → exit 0 · Ran 31 tests in 24.2s (2 jobs, 16 at a time; slowest: FromReview 11s, FromReviewRows 2s; cpu 14.2 s) / OK [ran] [tree d21725de1334031f3156fa1679afcee0c4118b4a] [world c30dcdb9a4] (2026-11-30T05:37:26Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d21725de1334] (2026-11-30T05:39:27Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree d21725de1334] (2026-11-30T05:40:08Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ac6b4854b6b6] (2026-11-30T05:41:36Z)
- (step 2) `python3 plugin/tests/run.py test_audit -k FromReview` → exit 0 · Ran 36 tests in 8.4s (2 jobs, 14 at a time; slowest: FromReview 5s, FromReviewRows 1s; cpu 3.2 s; waited 5 s of 8 s wall for a slot (60%), 5 s summed over jobs) / OK [ran] [tree d873f93c436c] [world c30dcdb9a4] (2026-12-02T00:40:14Z)
## Log
- 2026-11-29T21:15:47Z created
- 2026-11-29T21:30:31Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py']
- 2026-11-29T21:30:49Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_audit.py']
- 2026-11-29T21:33:20Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8232.builder.md
- 2026-11-29T21:36:14Z focused
- 2026-11-29T21:36:14Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T21:36:27Z focused
- 2026-11-30T03:29:52Z land: parked: its change lands in plugin/lib/sampo/lanes.py::cmd_lane (task T-8276 (session 3af5d5b6)), plugin/lib/sampo/lanes.py::remove (task T-8276 (session 3af5d5b6)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-11-30T05:17:01Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a4199d07660191f97 removed, work kept on worktree-agent-a4199d07660191f97 — recovery 2 of 2: red after merge
- 2026-11-30T05:17:07Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8232.builder.md
- 2026-11-30T05:17:22Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a95b798fb2d37f0bd: its start point is now this checkout's (was bb7eb764b); work done in the other is not in this diff
- 2026-11-30T05:17:22Z focused
- 2026-11-30T05:17:31Z focused
- 2026-11-30T05:33:30Z lane pilot: changes needed: adversary, edge after 1 fix round (the fix session moved the lane branch (it has no git)); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T05:36:25Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-30T05:36:46Z review (fm-reviewer, read at tip 2a034e9621; still open at 0dd7ceecd6): HIGH 'Verdict: changes requested' is not in _CHANGES_WORDS/_CHANGES_LINE/_VERDICT_CHANGES (lanes.py:4759,4806); HIGH '_Verdict_: changes needed' evades \bverdict\b since _ is a word char and the normaliser strips only backticks and ** (lanes.py:4095,4781,4819); MEDIUM _STRAY (lanes.py:4073) treats '- HIGH: 0 issues' and '- Low-level read' as unparsed findings, unlike auditrun's count-line rule (test_audit_run.py:206); also the _FINDING range split (lanes.py:4063, '\S+?' stops at file:219-236) is unfixed. ReDoS on _VERDICT_PREFIXED fixed at 2a034e9621. Full text: research/T-8232-review.md
- 2026-11-30T05:41:56Z lane pilot: changes needed: adversary, edge after 1 fix round (the fix session moved the lane branch (it has no git)); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T05:47:05Z lane pilot: lane pilot resolve gave up on the stopped lane after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-11-30T17:10:44Z blocked: the lane pilot gave up resolving its park; open findings: (intent): LOW plugin/lib/sampo/lanes.py:4809 _CHANGES_WORDS matches 'needs changes' with no negation, so a Result or Status line that says nothing needs changes (e.g. '** / +5 more findings (sampo task show T-8232); its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; the pilot's findings: (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-01T18:02:41Z unblocked: builder gave up on an older trunk; trunk has moved since: retry from the kept branch
- 2026-12-02T00:36:52Z focused
- 2026-12-02T11:12:20Z blocked: T-8232 stopped a third time (stalled 15+ min) after 2 recoveries: attempt 1 at 2026-12-01T18:28:17Z (?); attempt 2 at 2026-12-02T00:30:52Z (?)
- 2026-12-03T05:30:08Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a95b798fb2d37f0bd (branch worktree-agent-a95b798fb2d37f0bd kept: not merged)
- 2026-12-03T05:31:25Z unblocked
- 2026-12-03T05:35:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8232.builder.md
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5723 [FIX M, done, 3 steps] The builder brief's "Defects this project keeps shipping" section (lanes.py ~3297) is… — lesson: a substring filter needs the same junk flo…
- T-6043 [FEATURE M, done, 2 steps] Typed reviewer replies: one schema {lens, verdict, findings[{severity, file, line,… — lesson: Generate the format text and the parser f…
- T-5379 [SECURITY M, planned, 2 steps] Guard asks before a command sets FOREMAN_STATE, FOREMAN_HOME or SAMPO_HOME (slice B of T-5372) — lesson: A guard that judges raw te…
- decision 2026-11-29: [costly] Parked T-7834 at a one-way, ambiguous step: T-7829: the shadow build child runs with HOME (and XDG dirs) pointed at a fresh temp dir, never…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/lanes.py, plugin/tests/test_audit.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
