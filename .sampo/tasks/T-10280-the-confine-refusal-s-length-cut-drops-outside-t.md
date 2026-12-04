---
id: T-10280
type: FIX
tier: S
status: active
priority: normal
scope: [plugin/lib/sampo/outside.py, plugin/tests/test_outside.py, plugin/tests/test_brief_refusal_whole.py, plugin/tests/test_guard_exec_vectors.py, plugin/lib/fmguard.py]
depends_on: []
source: discovered
created: 2026-12-03T01:38:59Z
updated: 2026-12-03T22:36:33Z
asked: derived
plan_verify: [python3 -m unittest discover -s plugin/tests -p test_outside.py, python3 -m unittest discover -s plugin/tests -p test_brief_refusal_whole.py, ! grep -nE '^(<<<<<<<|=======|>>>>>>>)' plugin/lib/sampo/outside.py]
lane: ~/.claude/foreman.lanes/T-10280
lane_branch: foreman/T-10280
base: 25d6ead41316083cdc3501c889e0c91154f7fc60
base_tree: a9adcafdcb9269f1c3528fba94a2f5a97c98ce6d
lane_born: 2026-12-03T01:39:24Z
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-03T01:39:32Z
plan0_scope: [plugin/lib/sampo/outside.py, plugin/tests/test_outside.py, plugin/tests/test_brief_refusal_whole.py]
lane_started: 2026-12-03T01:39:40Z
builder_model: haiku
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_exec_vectors.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_exec_vectors.py
verified: strong
lane_passed: {"tree": "5a5ec38ad835ec0b8bfe4bfae1efec89ebcf1d81", "cmds": ["python3 plugin/tests/run.py test_builder -k writes_only_in_its_worktree"]}
review_tree: e0c37029336b
pilot_outcome: exception
pilot_reason: reviewed at 6005f8d341c9 and not accepted: sampo lane accept T-10280 says why
pilot_inputs: c0ff756549ce2aac0f542c36fee575db6430e44f2d401423e64c26a21034db24
pilot_ok: [intent:11200f4b3aea3c8ad01bd67845117b874029de16, edge:11200f4b3aea3c8ad01bd67845117b874029de16, operator:11200f4b3aea3c8ad01bd67845117b874029de16, maintainer:11200f4b3aea3c8ad01bd67845117b874029de16]
pilot_relayed: 2026-12-03T02:28:11Z
pilot_started: 1796268883
resolves: [changes_asked@2026-12-03T03:34:45Z]
recoveries: [run_unfinished@2026-12-03T03:34:51Z]
pilot_for: 2026-12-03T04:15:23Z
pilot_done_for: 2026-12-03T04:15:23Z
pilot_done_tip: 6005f8d341c9a3739adf511eb800bdc0297860dd
pilot_done_at: 2026-12-03T22:36:33Z
pilot_exc_tip: 6005f8d341c9a3739adf511eb800bdc0297860dd
pilot_exc_tries: 1
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T22:36:33Z
reviewed_tip: 6005f8d341c9a3739adf511eb800bdc0297860dd
accepted_tip: 6005f8d341c9a3739adf511eb800bdc0297860dd
accepted_at: 1796337382.6
builder_returned: 2026-12-03T04:15:23Z
returned_tip: 6371bdd9c18bce24f5e4657d0628646dfc001b5a
lane_stop: refused 2026-12-03T04:57:35Z
lane_stop_tip: 6371bdd9c18bce24f5e4657d0628646dfc001b5a
run_kept: ~/.claude/foreman.lanes/T-10280
resume_why: the land parked the lane: red_after_merge
---
# The confine refusal's length cut drops 'outside this builder's worktree', so a builder blocked on a path is not told why (seen fixing T-10276)
## Raw request
> The confine refusal's length cut drops 'outside this builder's worktree', so a builder blocked on a path is not told why (seen fixing T-10276)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a confine refusal keeps the reason sentence within the hook's length cap: the cut drops the tail advice, never the why — verify with `python3 plugin/tests/run.py test_builder -k writes_only_in_its_worktree`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red test that the reason survives the cut, then reorder or shorten the message
## Resume here
<!-- auto -->
- 2026-12-03T03:55:39Z steps 1/1 done
- git: foreman/T-10280; 3 uncommitted: plugin/lib/fmguard.py, plugin/tests/test_builder.py, plugin/tests/test_guard_cases.py
- touched since last checkpoint: plugin/tests/test_guard_cases.py, plugin/lib/fmguard.py, plugin/tests/test_builder.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_guard_exec_vectors -k keeps_its_reason` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 14 at a time; slowest: BuilderCheckConfine 0s; cpu 1.4 s) / OK [ran] [tree e296ca3e412c] [world c30dcdb9a4] (2026-12-03T01:44:39Z)
- (step 1) `python3 plugin/tests/run.py test_builder -k writes_only_in_its_worktree` → exit 0 · Ran 2 tests in 5.5s (2 jobs, 14 at a time; slowest: Contract.test_a_builder_writes_only_in_its_worktree 1s, Contract.test_a_fixer_writes_only_in_its_worktree_with_no_builder_brief 1s; cpu 2.6 s) / OK [ran] [tree a64e7bdde87f] [world c30dcdb9a4] (2026-12-03T02:14:23Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k t3720` → exit 0 · Ran 2 tests in 2.9s (1 jobs, 14 at a time; slowest: Batch6668 0s; cpu 1.4 s) / OK [ran] [tree a64e7bdde87f] [world c30dcdb9a4] (2026-12-03T02:14:27Z)
- (step 1) `python3 plugin/tests/run.py test_guard_exec_vectors -k keeps_its_reason` → exit 0 · Ran 1 tests in 3.6s (1 jobs, 14 at a time; slowest: BuilderCheckConfine 0s; cpu 1.4 s) / OK [ran] [tree a64e7bdde87f] [world c30dcdb9a4] (2026-12-03T02:14:32Z)
- `python3 plugin/tests/run.py test_guard_exec_vectors -k keeps_its_reason` → ✗ exit 1 · Ran 1 tests in 11.4s (1 jobs, 14 at a time; slowest: BuilderCheckConfine 0s; cpu 7.0 s) / FAILED (1 classes: test_guard_exec_vectors.BuilderCheckConfine) (start tree + this task's tests) [ran] [tree 1fdfabee0bc0] [world c30dcdb9a4] (2026-12-03T02:15:27Z)
- `python3 plugin/tests/run.py test_guard_exec_vectors -k keeps_its_reason` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 14 at a time; slowest: BuilderCheckConfine 0s; cpu 1.4 s) / OK [ran] [tree 1fdfabee0bc0] [world c30dcdb9a4] (2026-12-03T02:15:27Z)
- (ac 1) `python3 plugin/tests/run.py test_builder -k writes_only_in_its_worktree` → exit 0 · Ran 2 tests in 5.6s (2 jobs, 14 at a time; slowest: Contract.test_a_builder_writes_only_in_its_worktree 2s, Contract.test_a_fixer_writes_only_in_its_worktree_with_no_builder_brief 1s; cpu 2.6 s) / OK [ran] [tree 1fdfabee0bc0] [world c30dcdb9a4] (2026-12-03T02:15:44Z)
- (audit adversary) `guard/builder/hooks suites: 1277 run, 2 red (KnownVars, lane_rm_ignores_tool_caches) both red on base 25d6ead41 too; targeted confine tests green; red→green proved for the cut` → a path with '. To authorize' and /fm-trust cannot grow the brief or read as a grant (test_an_adversarial_path_cannot_forge_a_grant_in_the_brief) [tree 1fdfabee0bc0] (2026-12-03T02:15:44Z)
- (audit edge) `guard/builder/hooks suites: 1277 run, 2 red (KnownVars, lane_rm_ignores_tool_caches) both red on base 25d6ead41 too; targeted confine tests green; red→green proved for the cut` → a long path keeps the reason in the brief (test_a_long_confined_path_keeps_its_reason_in_the_brief) [tree 1fdfabee0bc0] (2026-12-03T02:15:44Z)
- (audit self) `guard/builder/hooks suites: 1277 run, 2 red (KnownVars, lane_rm_ignores_tool_caches) both red on base 25d6ead41 too; targeted confine tests green; red→green proved for the cut` → no findings [tree 1fdfabee0bc0] (2026-12-03T02:15:44Z)
- (ac 1) `python3 plugin/tests/run.py test_builder -k writes_only_in_its_worktree` → exit 0 · Ran 2 tests in 12.6s (2 jobs, 14 at a time; slowest: Contract.test_a_builder_writes_only_in_its_worktree 1s, Contract.test_a_fixer_writes_only_in_its_worktree_with_no_builder_brief 1s; cpu 2.6 s; waited 10 s of 13 s wall for a slot (76%), 17 s summed over jobs) / OK [ran] [tree 52bad27b96c7761e774ae9b57b0f98300cffc30d] [world c30dcdb9a4] (2026-12-03T02:16:58Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 52bad27b96c7] (2026-12-03T02:22:25Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 52bad27b96c7] (2026-12-03T02:22:25Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 52bad27b96c7] (2026-12-03T02:26:30Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 52bad27b96c7] (2026-12-03T02:26:30Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 52bad27b96c7] (2026-12-03T02:26:31Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ddb08935eb08] (2026-12-03T02:28:05Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree ddb08935eb08] (2026-12-03T02:28:06Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree ddb08935eb08] (2026-12-03T02:28:07Z)
- (ac 1) `python3 plugin/tests/run.py test_builder -k writes_only_in_its_worktree` → exit 0 · Ran 2 tests in 8.1s (2 jobs, 14 at a time; slowest: Contract.test_a_builder_writes_only_in_its_worktree 1s, Contract.test_a_fixer_writes_only_in_its_worktree_with_no_builder_brief 1s; cpu 7.7 s) / OK [ran] [tree ddb08935eb08e096ad6352ae88274341e057eeed] [world c30dcdb9a4] (2026-12-03T02:29:25Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c362c2df494c] (2026-12-03T03:43:53Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c362c2df494c] (2026-12-03T03:43:53Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree c362c2df494c] (2026-12-03T03:43:54Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree c362c2df494c] (2026-12-03T03:43:54Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c362c2df494c] (2026-12-03T03:48:23Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c362c2df494c] (2026-12-03T03:48:25Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree c362c2df494c] (2026-12-03T03:48:26Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree c362c2df494c] (2026-12-03T03:48:28Z)
- (audit intent) `sampo:fm-reviewer a2a638afc7c127421` → approve with nits, 0 findings [tree a118a5361ed6] (2026-12-03T03:56:42Z)
- (audit adversary) `sampo:fm-reviewer a2a638afc7c127421` → approve with nits, 1 finding [tree a118a5361ed6] (2026-12-03T03:56:42Z)
- (audit edge) `sampo:fm-reviewer a2a638afc7c127421` → approve with nits, 0 findings [tree a118a5361ed6] (2026-12-03T03:56:42Z)
- (audit operator) `sampo:fm-reviewer a2a638afc7c127421` → approve with nits, 0 findings [tree a118a5361ed6] (2026-12-03T03:56:42Z)
- (audit maintainer) `sampo:fm-reviewer a2a638afc7c127421` → approve with nits, 1 finding [tree a118a5361ed6] (2026-12-03T03:56:42Z)
- (step 1) `python3 plugin/tests/run.py test_builder -k writes_only_in_its_worktree` → exit 0 · Ran 2 tests in 7.8s (2 jobs, 14 at a time; slowest: Contract.test_a_builder_writes_only_in_its_worktree 2s, Contract.test_a_fixer_writes_only_in_its_worktree_with_no_builder_brief 1s; cpu 2.7 s) / OK [ran] [tree e0c37029336b] [world c30dcdb9a4] (2026-12-03T04:02:54Z)
- (audit self) `sampo:fm-reviewer pass + own read of the diff` → approve with nits: brief anchors on the detail, tail is the grant sentence alone, confine keeps its why; one nit fixed (docstring); tests: exec_vectors 99 OK, guard_cases 34 OK, builder 86 (one pre-existing lanes.py failure), guard 352 (one pre-existing KnownVars failure, cli option untouched) [tree e0c37029336b] (2026-12-03T04:02:59Z)
- (audit adversary) `sampo:fm-reviewer adversary lens` → LOW only: a forged grant inside a path can show as text in the brief head before 'is outside'; the grant sentence is taken only after the detail; the test accepts it; no fix [tree e0c37029336b] (2026-12-03T04:03:00Z)
- (audit maintainer) `sampo:fm-reviewer maintainer lens` → LOW docstring says one grant sentence: fixed; LOW tail cap can drop the .fm-scratch location for a very long worktree path: kept (pre-existing cap), noted [tree e0c37029336b] (2026-12-03T04:03:01Z)
- (audit intent) `sampo:fm-reviewer intent lens` → ok: the cut keeps the why right after the path and drops the advice tail [tree e0c37029336b] (2026-12-03T04:03:04Z)
- (audit edge) `sampo:fm-reviewer edge lens` → ok: anchored branch fits for confine (tail capped, why about 70 chars) [tree e0c37029336b] (2026-12-03T04:03:05Z)
- (audit operator) `sampo:fm-reviewer operator lens` → ok: brief runs only on a denial, no per-call cost [tree e0c37029336b] (2026-12-03T04:03:06Z)
- (audit adversary) `sampo:fm-reviewer pass (approve with nits, nit fixed), self read, adversary/intent/edge/operator/maintainer recorded; acceptance evidence exit 0` → LOW display-only residual, accepted and decided [tree e0c37029336b] (2026-12-03T04:03:35Z)
- (audit maintainer) `sampo:fm-reviewer pass (approve with nits, nit fixed), self read, adversary/intent/edge/operator/maintainer recorded; acceptance evidence exit 0` → LOW docstring fixed [tree e0c37029336b] (2026-12-03T04:03:35Z)
- (audit self) `sampo:fm-reviewer pass (approve with nits, nit fixed), self read, adversary/intent/edge/operator/maintainer recorded; acceptance evidence exit 0` → no findings [tree e0c37029336b] (2026-12-03T04:03:35Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e0c37029336b] (2026-12-03T04:10:34Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e0c37029336b] (2026-12-03T04:10:34Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e0c37029336b] (2026-12-03T04:10:35Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e0c37029336b] (2026-12-03T04:10:35Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e0c37029336b] (2026-12-03T04:10:35Z)
- (ac 1) `python3 plugin/tests/run.py test_builder -k writes_only_in_its_worktree` → exit 0 · Ran 2 tests in 3.4s (2 jobs, 14 at a time; slowest: Contract.test_a_builder_writes_only_in_its_worktree 1s, Contract.test_a_fixer_writes_only_in_its_worktree_with_no_builder_brief 1s; cpu 2.6 s) / OK [ran] [tree e0c37029336bbc50d9cfdbf4625eb1b5966ca803] [world c30dcdb9a4] (2026-12-03T04:15:29Z)
- (audit intent) `builder self-review at tip f0d14eba74; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_builder -k writes_only_in_its_worktree OK (2 tests); test_guard_exec_vectors+test_guard_cases 142 OK; the why follows the path in the confine refusal and survives the brief cut [tree 38b15ba6d6de] (2026-12-03T12:57:18Z)
- (audit adversary) `builder self-review at tip f0d14eba74; lead check: read fmguard.py brief() diff as adversary` → adversary: brief() only shortens a denial's own text; the grant sentence is taken only after the detail, a forged grant in a path shows as text, never as a grant; no new exec or read path [tree 38b15ba6d6de] (2026-12-03T12:57:20Z)
- (audit edge) `builder self-review at tip f0d14eba74; lead check: trunk merged, criteria re-run in the lane` → edge: long path, ' . ' in path, no-sentence-end and no-grant fallbacks covered by test_guard_exec_vectors and test_guard_cases, 142 OK [tree 38b15ba6d6de] (2026-12-03T12:57:20Z)
- (audit intent) `builder self-review at tip 6005f8d341; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_outside 19 OK, test_brief_refusal_whole 5 OK, no conflict markers; test_docs test_left_out test_fast_equiv 164 tests OK; the brief keeps the confine why after the path [tree 5a5ec38ad835] (2026-12-03T22:36:13Z)
- (audit adversary) `builder self-review at tip 6005f8d341; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read the fmguard.brief diff as an adversary: grant search starts after the detail so a path forging 'To authorize' gets no grant; tests with forged-grant paths pass; no secfindings section for T-10280; no guard weakened [tree 5a5ec38ad835] (2026-12-03T22:36:13Z)
- (audit edge) `builder self-review at tip 6005f8d341; lead check: trunk merged, criteria and repo-shape re-run in the lane` → paths holding '. ', 300-char paths and parse-fallback details covered by new tests, all pass; brief length stays within BRIEF [tree 5a5ec38ad835] (2026-12-03T22:36:14Z)
- (ac 1) `python3 plugin/tests/run.py test_builder -k writes_only_in_its_worktree` → exit 0 · Ran 2 tests in 31.3s (2 jobs, 16 at a time; slowest: Contract.test_a_builder_writes_only_in_its_worktree 6s, Contract.test_a_fixer_writes_only_in_its_worktree_with_no_builder_brief 3s; cpu 3.1 s; waited 20 s of 31 s wall for a slot (64%), 32 s summed over jobs) / OK [ran] [tree 5a5ec38ad835ec0b8bfe4bfae1efec89ebcf1d81] [world c30dcdb9a4] (2026-12-03T22:36:31Z)
## Log
- 2026-12-03T01:38:59Z created
- 2026-12-03T01:39:19Z planning pass: scope plugin/lib/sampo/outside.py, plugin/tests/test_outside.py, plugin/tests/test_brief_refusal_whole.py
- 2026-12-03T01:39:24Z lane: ~/.claude/foreman.lanes/T-10280 on foreman/T-10280
- 2026-12-03T01:39:32Z focused
- 2026-12-03T01:39:32Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-03T01:39:54Z focused
- 2026-12-03T01:42:01Z set scope=['plugin/lib/sampo/outside.py', 'plugin/tests/test_outside.py', 'plugin/tests/test_brief_refusal_whole.py', 'plugin/tests/test_guard_exec_vectors.py', 'plugin/lib/fmguard.py']
- 2026-12-03T01:42:01Z steer: widened scope to plugin/lib/fmguard.py (the confine message and brief() cut live there) and plugin/tests/test_guard_exec_vectors.py (red test for the cut); the planning lease named outside.py, which the refusal does not touch
- 2026-12-03T02:16:08Z done
- 2026-12-03T02:16:21Z committed 2c534eb484 (4 files)
- 2026-12-03T02:16:42Z fm run: its session returned; the lane pilot reviews it
- 2026-12-03T03:36:30Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-12-03T03:43:57Z lane pilot: changes needed: adversary after 1 fix round; escalated after one builder relaunch, not marked changes_asked: sampo next names it, and a new fix needs its own findings (1 fix round spent)
- 2026-12-03T03:47:46Z scope: widened to plugin/tests/test_guard_cases.py and plugin/tests/test_builder.py: the review's dot-space and parse-fallback brief tests and the long-path reason assertion live there
- 2026-12-03T04:03:24Z scope: plugin/tests/test_guard_cases.py holds the review's DenialBrief tests (dot-space confine, parse-fallback forged grant); CHANGELOG.md carries the entry from the earlier commits
- 2026-12-03T04:04:09Z done
- 2026-12-03T04:04:29Z committed 6371bdd9c1 (3 files)
- 2026-12-03T04:15:23Z fm run: its session returned; the lane pilot reviews it
- 2026-12-03T04:57:32Z left out of a merge train: its merge turns the repo-shape classes red (test_guard.KnownVars)
- 2026-12-03T04:57:35Z land: parked: its merge turns the repo-shape classes red (test_guard.KnownVars)
- 2026-12-03T22:36:33Z lane pilot: reviewed at 6005f8d341c9 and not accepted: sampo lane accept T-10280 says why
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8437 [FIX M, done, 2 steps] Batch: The intent audit reviewer still Reads t…; Builders and fixers cannot read their b… — lesson: A file a builder reads must sit in its …
- T-5730 [FIX M, blocked, 3 steps] PreToolUse hooks time out and block commands under load: measure the hook's p50/p99 at…
- T-6653 [FIX M, done, 4 steps] Batch: The Ward refuses git merge in a builder…; Sampo init (and the first lane in a rep…; The main session settling a … — lesson: A destru…
- decision 2026-12-02: [check: python3 plugin/tests/run.py test_landlock] T-8423 residual: the lanes-home trust is path-based in _runner_path; git worktree add is not refu…
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_outside.py
## Files touched
- plugin/tests/test_guard_exec_vectors.py
- plugin/lib/fmguard.py
- plugin/tests/test_guard.py
- .fm-scratch/probe.py
- CHANGELOG.md
- plugin/tests/test_builder.py
- plugin/tests/test_guard_cases.py
