---
id: T-6774
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: [plugin/hooks/hook, plugin/lib/sampo/cli.py, plugin/lib/sampo/gitkept.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/map.py, plugin/lib/sampo/posthot.py, plugin/lib/sampo/release.py, plugin/lib/sampo/watch.py, plugin/tests/test_affected_narrow_links.py, plugin/tests/test_full_pass_shared.py, plugin/tests/test_git_kept.py, plugin/tests/test_git_kept_hooks.py, plugin/tests/test_parser_segments.py, plugin/tests/test_post_lean.py]
depends_on: [T-4288, T-5000, T-5046, T-5095, T-5096, T-5098, T-5106, T-5115]
source: user
created: 2026-11-26T01:51:10Z
updated: 2026-11-26T01:51:10Z
asked: derived
batch: [T-5099, T-5100, T-5101, T-5111, T-5118, T-5119]
---
# Batch: One tree runs the uncached full suite o…; A changed line of the parser selects th…; A non-hub module linked test…
## Raw request
> T-5099: Child a2 of T-4309 (Tests cost what changed): One tree runs the uncached full suite once
> T-5100: Child b5 of T-4309 (Tests cost what changed): A changed line of the parser selects the tests of its verb
> T-5101: Child b2 of T-4309 (Tests cost what changed): A non-hub module linked tests narrow by changed function too
> T-5111: Child postlean of T-4312 (Ten percent CPU at a hundred agents): PostToolUse for read-only tools skips the hook library
> T-5118: Child gitkept of T-4312 (Ten percent CPU at a hundred agents): Read-only verbs reuse git answers
> T-5119: Child gitkepthooks of T-4312 (Ten percent CPU at a hundred agents): The context hooks and fm ui share the kept git answers
## Interpretation
Reading 1: do T-5099, T-5100, T-5101, T-5111, T-5118, T-5119 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6774. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5099: a ship clean uncached full run is kept by its tree through lanes.pm_full_pass; the post-merge verify of a merge whose tree has that pass in this environment records green from it with no suite run and counts it as its uncached run; a later ship of the same tree takes it too — verify with `python3 plugin/tests/run.py test_full_pass_shared`
- [ ] T-5100: map.ran_tests names the verb segment a changed line of _build_parser falls in, so a new flag on one verb selects only the test modules whose records hold that segment or the whole builder, and a change before the first add selects every class that ran the builder — verify with `python3 plugin/tests/run.py test_parser_segments`
- [ ] T-5101: a one-function edit to a .py file that is no hub keeps only the linked tests whose run-cache records ran a changed function or read the file whole, plus a test named after the file or marking it, a linked test with no function-keyed record, and every test the other sources add — verify with `python3 plugin/tests/run.py test_affected_narrow_links`
- [ ] T-5111: a PostToolUse Read, Grep or Glob call writes the same tool row and seen mark as the full path and its hook_cpu row to cpu.jsonl without importing sampo.hooks, and a call with an urge, a pause stamp, a risk folder or a pending prompt takes the full path — verify with `python3 plugin/tests/run.py test_post_lean`
- [ ] T-5118: a read-only verb that asks a ref-only git question asked earlier in the call or by the last call, refs standing still, starts no git; a moved ref asks again; a verb that writes refs never reuses an answer — verify with `python3 plugin/tests/run.py test_git_kept`
- [ ] T-5119: a SessionStart or UserPromptSubmit hook that asks a ref-only git question the last call asked, refs standing still, starts no git, a moved ref asks again, and fm ui keeps its answers through gitkept.kept in the same cache file — verify with `python3 plugin/tests/run.py test_git_kept_hooks`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5099: release.ship records its own full pass (tree, cmd, env, and the checks it ran once T-4308 gives rows a checks field) with lanes.pm_full_pass after a clean run  <- CURRENT
2. [ ] T-5099: pm_verify and _pm_green_at look up lanes.pm_full_passes for the tree first and say whose pass they took
3. [ ] T-5100: the diff-to-function mapping in map.py (_ran_quals) splits _build_parser by the segment rule run.py values() uses (run.py imports no sampo module, so the rule is written twice), and a test holds both to the same segments on the real cli.py
4. [ ] T-5101: in cli.affected, narrow the map links of every changed .py file that has function-keyed records the way _hub_tests narrows a hub, reading which linked tests hold function-keyed records from a map.py reader beside ran_tests; a change that cannot be mapped keeps every link
5. [ ] T-5101: sampo check --affected --why (T-4288) says per file how many links the narrowing dropped
6. [ ] T-5111: write test_post_lean comparing rows from both paths, then posthot.run and the branch in hooks/hook after the mirrored part, stdin read once and handed on
7. [ ] T-5118: write test_git_kept counting git processes, then gitkept.kept (the kept answers keyed on core.git_stamp, as watch._git_kept keeps them) and gitkept.READ_ONLY turned on around those verbs in cli.main
8. [ ] T-5119: write test_git_kept_hooks counting git processes, then gitkept.kept around session_start and the prompt hook, and watch._git_kept as a call to it
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:10Z created
## Follow-ups captured
