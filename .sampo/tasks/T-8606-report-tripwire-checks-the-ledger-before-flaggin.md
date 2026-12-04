---
id: T-8606
type: FIX
tier: M
status: active
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T05:46:34Z
updated: 2026-12-04T00:08:47Z
asked: verbatim
inferred_deps: [T-6682]
inferred_why: T-6682: named in its request
builder: 2026-12-03T05:59:14Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_315d858f-8c5-114
lane_branch: worktree-wf_315d858f-8c5-114
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 57
predict_attempts: 1
plan0_at: 2026-12-03T08:07:31Z
plan0_scope: []
lane_started: 2026-12-03T08:09:59Z
reviewed_tip: f7a2fb6491fb352993e1351c975cb233ca56a757
ptier: normal
ptier_why: agent-driving prose: plugin/agents/fm-builder.md
accepted_tip: f7a2fb6491fb352993e1351c975cb233ca56a757
accepted_at: 1796342927.3
---
# Report tripwire checks the ledger before flagging, and builder reports carry one check…
## Raw request
> FIX: Report tripwire checks the ledger before flagging, and builder reports carry one check line per criterion
>   4,713 tripwire flags since 2026-11-22; in a 160-row sample, 151 of 158 matched flags had passing evidence on the ledger (about 96% false positives): criterion never mentioned 72, claim with no output shown 43, file outside scope 25.
>   Cause: tripwire.py reads the report text only; builder reports cut at the 3,000-character cap drop criteria.
>   Fix: pass the task's ledger evidence to tripwire.py and skip flags it refutes; brief_ready (lanes.py:6108) and brief.md require one ✓/✗ line per criterion inside the cap.
>   Overlaps: T-6682 T-8282.
> CONTEXT: The user asked on 2026-11-29: "Can all coand failures, agent failures, review failures, be entirely mined in detail and have batch task fixes so stuff like them stops happening, but not 1-1, just genuinely all issues." Mined: the ledger since 2026-11-22 (23,386 lens findings, 4,713 tripwire flags, every command, agent and review failure event), grouped by root cause. Each item below is one class: fix the class, not the instance, and fold the overlapping tasks it names into it.
> DONE-WHEN: a report whose claims the ledger evidences raises no flag, and a missing criterion line still flags :: python3 plugin/tests/run.py test_hooks_subagent
## Interpretation
Reading 1 (chosen): the reply tripwire (plugin/lib/sampo/tripwire.py, called from hooks.py SubagentStop ~line 11117) reads only the report text, so a report cut at the builder's 3000-character cap draws 'criterion never mentioned' and 'claim with no output' flags the ledger already refutes; fix: show the model the task's ledger evidence per criterion, let flags carry a kind and criterion number, drop a criterion or claim flag the ledger refutes, and make plugin/agents/fm-builder.md put the one compact check line per criterion first so the cap cuts prose, not criteria. Reading 2 (ruled out): edit brief_ready (lanes.py:6849, which now only briefs lanes) and templates/brief.md as the request names; neither shapes the builder's report, fm-builder.md does (its Report paragraph, line 112), and T-6682 / T-8282 do not touch tripwire (T-6682 is ward evidence flags, T-8282 a flaky board_posture test), so there is no overlap to fold.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a report whose criterion flag or claim flag the ledger evidences (passing ran evidence for that criterion) logs no tripwire finding, and the prompt shows that evidence to the reader — verify with `python3 plugin/tests/run.py test_board_posture -k tripwire_ledger_refutes`
- [ ] a criterion with no ledger evidence that the report never mentions still logs its flag, and a plain-string or scope flag still logs — verify with `python3 plugin/tests/run.py test_board_posture -k tripwire_ledger_keeps`
- [ ] the fm-builder.md Report paragraph asks for one check line per criterion first, inside the cap, and the existing tripwire and subagent tests stay green — verify with `python3 plugin/tests/run.py test_board_posture -k tripwire_report_shape`
## Non-goals
## Approach (options → choice → why)
Option 1: ledger-aware flags in tripwire.py (prompt_for adds each criterion's recorded evidence line; SYSTEM allows a flag as {kind: claim|criterion|scope, ac: N, text}; read() drops a criterion flag whose ac has passing ran evidence and a claim flag when every criterion has it; scope and plain-string flags still log) plus one fm-builder.md Report line; likely outcome: most false positives drop with no model change in cost. Option 2: use-what-exists: only tell the model the evidence in the prompt and trust it; likely outcome: Haiku still flags, not testable without a model, no hard guarantee. Option 3: do-less: only reorder the builder report in fm-builder.md; fails if: reports still get flagged when the ledger holds the proof, the 96% measured cause is the reader not seeing the ledger. Option 4: skip tripwire flags for any task with a closed ledger; fails if: a missing criterion line is no longer flagged, which the done-when requires. Choice 1 (80%): deterministic refutation by ledger plus the prompt hint is testable with the stub model and keeps a real missing criterion flagged.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/lib/sampo/hooks.py, plugin/tests/test_lane_brief.py, CHANGELOG.md; past FIXes T-6668, T-6677, T-6698, T-6896, T-8282.
## Execution prompt
## Steps
1. [ ] Tests first in plugin/tests/test_board_posture.py using _tripwire_setup (two criteria alpha and beta): (a) add passing ran evidence for ac 1 via the task API (c.find_brief(p,'T-0001').add_evidence(cmd, 'exit 0', ac=1, ran=True) then save), stub ask returns {kind: criterion, ac: 1} and a claim flag, assert no tripwire findings and that the prompt contains the evidence line (test_tripwire_ledger_refutes); (b) ac 2 with no evidence and a kind criterion ac 2 flag plus a plain string flag still log two findings (test_tripwire_ledger_keeps); (c) read plugin/agents/fm-builder.md and assert its Report paragraph names one check line per criterion first and the 3000 cap (test_tripwire_report_shape). Run all three red.
2. [ ] In plugin/lib/sampo/tripwire.py: prompt_for adds an 'Evidence the ledger holds' block (per criterion n, its passing ran line from b.evidence() matched by core._EV_RE, clipped); SYSTEM says a criterion with ledger evidence needs no mention and flags may be {kind, ac, text}; parse keeps strings and normalizes dict flags (kind, ac, text) without breaking existing string callers; read() loads the brief once, adds _refuted(b, flag) (criterion: ac has passing ran evidence; claim: every criterion has it) and logs only unrefuted flags, still never raising.  <- CURRENT
3. [ ] In plugin/agents/fm-builder.md (the Report paragraph near line 112, and the cap rule on line 109): start the report with one compact check line per criterion (criterion number, command, result), before any prose, so the 3000 cap cuts prose not criteria. Run python3 plugin/tests/run.py test_board_posture -k tripwire and test_hooks_subagent, all green; note in the task log that brief_ready and templates/brief.md were not the right place.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_board_posture -k tripwire_ledger_refutes` → ✗ exit 1 · run.py: no test matches test_board_posture with -k tripwire_ledger_refutes [ran] [world c30dcdb9a4] (2026-12-03T05:58:39Z)
- (ac 2) `python3 plugin/tests/run.py test_board_posture -k tripwire_ledger_keeps` → ✗ exit 1 · run.py: no test matches test_board_posture with -k tripwire_ledger_keeps [ran] [world c30dcdb9a4] (2026-12-03T05:58:39Z)
- (ac 3) `python3 plugin/tests/run.py test_board_posture -k tripwire_report_shape` → ✗ exit 1 · run.py: no test matches test_board_posture with -k tripwire_report_shape [ran] [world c30dcdb9a4] (2026-12-03T05:58:39Z)
- `python3 plugin/tests/run.py test_board_posture -k tripwire_ledger_refutes` → ✗ exit 1 · Ran 1 tests in 8.7s (1 jobs, 16 at a time; slowest: BoardPosture 0s; cpu 7.2 s) / FAILED (1 classes: test_board_posture.BoardPosture) (start tree + this task's tests) [ran] [tree 662fcac510a4] [world c30dcdb9a4] (2026-12-03T14:24:18Z)
- `python3 plugin/tests/run.py test_board_posture -k tripwire_ledger_refutes` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 16 at a time; slowest: BoardPosture 0s; cpu 1.5 s) / OK [ran] [tree 662fcac510a4] [world c30dcdb9a4] (2026-12-03T14:24:18Z)
- (audit intent) `builder self-review at tip f7a2fb6491; lead check: trunk merged, criteria re-run in the lane` → three criterion commands pass (1 test each) plus test_hooks_subagent 21 OK; task prove: red on start tree, green now; diff matches the brief [tree 662fcac510a4] (2026-12-03T14:24:29Z)
- (audit adversary) `builder self-review at tip f7a2fb6491; lead check: trunk merged, criteria re-run in the lane` → tripwire.py and fm-builder.md only, no guard or secret code; a refuted flag is advisory-only and never gates; scope, plain-string and unevidenced criterion flags still log; no secfindings for T-8606 [tree 662fcac510a4] (2026-12-03T14:24:30Z)
- (audit edge) `builder self-review at tip f7a2fb6491; lead check: trunk merged, criteria re-run in the lane` → no brief or unreadable ledger refutes nothing (try/except notes why); plain strings kept; ledger_keeps test covers the unrefuted cases [tree 662fcac510a4] (2026-12-03T14:24:31Z)
- (audit intent) `builder self-review at tip f7a2fb6491; lead check: trunk merged (up to date), criteria and repo-shape re-run in the lane` → 3 tripwire criteria tests OK; test_hooks_subagent 38 OK; test_docs test_left_out test_fast_equiv 188 OK plus 46 cached green; diff matches the three criteria [tree 662fcac510a4] (2026-12-04T00:08:37Z)
- (audit adversary) `builder self-review at tip f7a2fb6491; lead check: trunk merged, criteria and repo-shape re-run in the lane` → no guard/ward/consent code touched; tripwire is advisory only; flags dropped only when the ledger holds passing ran evidence; scope and plain-string flags never refuted; no secrets or exec surface added [tree 662fcac510a4] (2026-12-04T00:08:38Z)
- (audit edge) `builder self-review at tip f7a2fb6491; lead check: trunk merged, criteria and repo-shape re-run in the lane` → no brief or unreadable ledger refutes nothing; criterion with no ledger evidence still flags; plain-string flags still log; covered by tripwire_ledger_keeps [tree 662fcac510a4] (2026-12-04T00:08:38Z)
## Log
- 2026-11-30T05:46:34Z created
- 2026-12-03T05:59:14Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8606.builder.md
- 2026-12-03T08:07:31Z focused
- 2026-12-03T08:07:31Z predicted from its closes: 57 min, 1 attempt(s)
- 2026-12-03T08:09:24Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8608 [FIX M, planned, 4 steps] Reviewers bind to the brief path in their prompt, so verdicts land on the right task and…
- T-8670 [FIX L, planned, 4 steps] Batch: review and close judged by tree, paid only when it can change the outcome
- T-8619 [FIX M, planned, 2 steps] Finding parser keeps whole findings: no bare-number bodies, no fragments, no prose read as a severity, no task-less fin…
- decision 2026-11-30: T-6820: split the batch instead of building it here; the 8 left-out items need separate tasks with real verify targets
