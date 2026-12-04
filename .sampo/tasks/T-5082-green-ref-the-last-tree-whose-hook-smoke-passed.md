---
id: T-5082
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/greenref.py, plugin/tests/test_greenref.py]
depends_on: []
source: user
created: 2026-11-19T06:10:16Z
updated: 2026-11-30T03:59:40Z
parent: T-4308
big_key: c1
big_sig: 611ec342
harness_plan: big
builder_model: haiku
big_base: ce7825e6ef0e45d0ac7f477992906fa5c9797beb
base: 205e66afab19a63c750bab4349bd5f7506e66da1
base_tree: 8c125ce0ca237184f19641553680c296ff6fbbd7
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-19T14:02:47Z
plan0_scope: [plugin/lib/sampo/greenref.py, plugin/tests/test_greenref.py]
builder_returned: 2026-11-19T14:40:48Z
lane_stop: merged 2026-11-21T21:03:02Z
verified: strong
unproven: [docs]
---
# Green ref: the last tree whose hook smoke passed
## Raw request
> Child c1 of T-4308 (Live at once, proved behind): Green ref: the last tree whose hook smoke passed
## Interpretation
T-4308's Design, the interfaces this child touches:
- interface: greenref.HOOK_REF is refs/sampo/green/hook, a local ref never pushed; greenref.mark(main, sha) and greenref.read(main) -> sha or None, in plugin/lib/sampo/greenref.py
## Assumptions (confidence)
## Acceptance criteria
- [x] greenref.mark then read gives the sha in a fixture repo; read gives None with no ref; marking a sha the repo lacks is refused; the ref lives outside refs/heads and refs/tags so pushing the branch never carries it — verify with `python3 plugin/tests/run.py test_greenref`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests on a temp git repo, then HOOK_REF, mark (git update-ref) and read (git rev-parse --verify -q)
## Resume here
## Docs impact
MASTER.md (one lib-module bullet), docs/map/files-lib-5.md (the fmgreenref line)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_greenref 2>&1 | tail -15` → ✗ exit 1 · Ran 12 tests in 3.3s (1 jobs, 8 at a time; slowest: GreenRef 1s; cpu 1.9 s) / FAILED (1 classes: test_greenref.GreenRef) [ran] [tree 9a8d3698d564] [world c30dcdb9a4] (2026-11-19T14:03:43Z)
- (ac 1) `python3 plugin/tests/run.py test_greenref 2>&1 | tail -15` → exit 0 · Ran 12 tests in 8.4s (1 jobs, 8 at a time; slowest: GreenRef 1s; cpu 4.7 s) / OK [ran] [tree 4c21c6dfa784] [world c30dcdb9a4] (2026-11-19T14:03:58Z)
- (step 1) `python3 plugin/tests/run.py test_greenref 2>&1 | tail -15` → exit 0 · Ran 12 tests in 8.4s (1 jobs, 8 at a time; slowest: GreenRef 1s; cpu 4.7 s) / OK [ran] [tree 4c21c6dfa784] [world c30dcdb9a4] (2026-11-19T14:03:58Z)
- (step 1) `python3 plugin/tests/run.py test_greenref` → exit 0 · Ran 0 tests in 4.7s (0 jobs, 8 at a time; slowest: ; cpu 1.8 s); 12 more green in the cache / OK [ran] [tree 0d60278bd70e] [world c30dcdb9a4] (2026-11-19T14:40:36Z)
- (audit intent) `read greenref.py (47 lines) and the 12 tests against the criterion` → met: mark refuses non-hex, absent or non-commit values before git sees them and leaves the old ref; read gives None for no ref, a pruned commit or a non-repo; a real bare-remote push of main, --all and --tags carries no refs/sampo ref; a linked worktree reads the main checkout's ref [tree 0d60278bd70e] (2026-11-19T14:41:11Z)
- (audit adversary) `what reaches git argv and env; which push or clone could carry the ref` → only a fullmatch hex string plus ^{commit} reaches rev-parse, and update-ref gets the resolved full sha; GIT_DIR, GIT_WORK_TREE and GIT_INDEX_FILE are dropped; no --mirror or refs/* push exists in plugin/lib/sampo (grep), so the ref stays local [tree 0d60278bd70e] (2026-11-19T14:41:12Z)
- (audit operator) `cost per call` → two or three git calls with a 15 s cap, run once per hook smoke pass; no new process on the hot path [tree 0d60278bd70e] (2026-11-19T14:41:12Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_rules test_agents test_ambient test_away test_bench_hooks test_board_export test_board_hooks test_board_posture test_board_verbs test_bookkeeping test_breaker test_bus test_cardauthor test_cloned_config test_close_fields_tail test_close_gates test_code test_code_hardening test_context_tax test_contract test_cpu_cap_count test_crash_hygiene test_design_tokens test_docexamples test_docs test_docsdrift test_doctor test_doctrace test_ecosystem test_editverdict test_exam test_find test_finish_refusal_round test_firewall test_fits test_followups test_foresight test_gatemap test_genesis test_goal test_greenref test_guard_writer_index test_hand_close_covered test_hooks test_inbox_spec test_lane_land test_lanes test_left_out test_library test_map_room test_mcp test_models test_moons_scale test_outside test_parallel test_pause_both test_pause_owner test_private_terms test_profile test_prompt_lock test_proof test_prove test_racemetrics test_readme test_recover test_redefinitions test_relate test_release test_rename_aliases test_rename_scan test_repro test_resilience test_rewind test_risk test_risk_collisions test_robustness test_round_f test_round_g test_run test_run_cache test_sampo_spelling test_sandbox test_scaffold test_scout test_second test_selfcheck test_serve test_session_fixes test_setup test_showpieces test_site test_site_build test_site_hero test_site_shell test_small_cards test_smith_repair test_smith_survey test_snapshots test_spar test_stale test_suite_hygiene test_sync test_tidy test_tool_taint test_ui_signals test_unattended test_visibility test_wants_hardening && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · test_docexamples.DocExamples · Ran 3431 tests in 3482.1s (1754 jobs, 4 at a time; slowest: Compare 109s, KeptArmPairs 82s, KeptArmPick 59s; cpu 3399.2 s; waited 3466 s of 3482 s wall for a slot (100%), 9401 s summed over jobs); 1933 more green in the cache; joined 6 (28 tests green in a run beside this one); flaky 1 (red before on these inputs, green now) / FAILED (1 classes: test_docexamples.DocExamples) [ran] [tree 0d60278bd70e] [world c30dcdb9a4] (2026-11-20T02:40:29Z)
- (ac 1) `python3 plugin/tests/run.py test_greenref` → exit 0 · Ran 12 tests in 4.7s (1 jobs, 16 at a time; slowest: GreenRef 0s; cpu 4.2 s) / OK [ran] [tree e6103fce75a0] [world c30dcdb9a4] (2026-11-21T21:18:15Z)
- `fm prove --infra` → ✗ exit 1 · fail     install.sh [shellcheck]: exit 1: In install.sh line 109: | mkdir -p -m 700 "$SAMPO_HOME/state"   # T-2282: private when new (an existing folder keeps its mode): prove's trust reads it | ^-- SC2174 (warning): When used with -p, -m only applies to the deepest directory. / infra: 0 passed, 1 failed, 0 unproven [ran] [tree e6103fce75a0] [world c30dcdb9a4] (2026-11-21T21:18:15Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 84f18edcec92] [world c30dcdb9a4] (2026-11-22T02:49:53Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6b9446bc1)` → as recorded before the merge, after lane tip 6b9446bc1 [tree 84f18edcec92] (2026-11-22T02:49:53Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6b9446bc1)` → as recorded before the merge, after lane tip 6b9446bc1 [tree 84f18edcec92] (2026-11-22T02:49:53Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6b9446bc1)` → as recorded before the merge, after lane tip 6b9446bc1 [tree 84f18edcec92] (2026-11-22T02:49:53Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6b9446bc1)` → as recorded before the merge, after lane tip 6b9446bc1 [tree 84f18edcec92] (2026-11-22T02:49:53Z)
## Log
- 2026-11-19T06:10:16Z created
- 2026-11-19T14:02:27Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5082.builder.md
- 2026-11-19T14:02:47Z focused
- 2026-11-19T14:02:47Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-19T14:40:48Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T14:41:11Z scope: MASTER.md, docs/map/files-lib-5.md and the plugin/lib/fmgreenref.py shim added by the builder: a new plugin/lib module needs its shim, MASTER bullet and map line (test_docs checks the bullet)
- 2026-11-19T14:41:15Z check started on 6b9446bc1 (pid 381338, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5082.log)
- 2026-11-19T14:41:15Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T14:57:51Z repo-shape modules green on 6b9446bc1: the check runs the rest without the classes
- 2026-11-19T14:57:51Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-20T01:42:21Z batch check of 5 lanes was red on 6b9446bc1: each lane is checked alone in turn
- 2026-11-20T02:40:29Z its lane's check is red: test_docexamples.DocExamples (tip 6b9446bc1; no retry until the tip moves)
- 2026-11-21T21:03:02Z merged worktree-agent-ab4cd1d5c3050521b in merge train
- 2026-11-21T21:18:16Z land: close refused: T-5082 not finished; failing (recorded):; final: fm prove --infra → fail install.sh [shellcheck]: exit 1: In install.sh line 109: | mkdir -p -m 700 "$SAMPO_HOME/state" # T-2282: private when new (an existing folder keeps its mode): prove's trust reads it | ^-- SC2174 (warning): When used with -p, -m only applies to the deepest directory.; its lane is kept @ e669b7dd66fd 6b9446bc1 5655358fee6c
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T02:15:17Z land: close refused: T-5082 not finished, nothing ran: 1 thing missing; T-5082: the newest full sampo check on this tree failed (python3 plugin/tests/bench_hooks.py --runs 20): fix it and run sampo check again before closing; its lane is kept @ e669b7dd66fd 6b9446bc1 c17377dad809
- 2026-11-22T02:50:00Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T02:50:09Z done
- 2026-11-22T02:50:15Z committed 1a51903f6 (1 file)
- 2026-11-22T04:33:14Z scope: CHANGELOG.md holds the task's own release line, which the close requires
- 2026-11-25T22:56:27Z not reverted for test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, 4 left out: already fail on 644238c85's first parent (trunk-red)
- 2026-11-25T22:56:38Z settled: test_docexamples.DocExamples pass on 61cb7ebf6; the revert of 644238c85 did not apply and none is needed (fixed forward)
- 2026-11-30T03:59:40Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ab4cd1d5c3050521b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5088 [FEATURE M, planned, 2 steps] A guard or gate that raises on the live tree is answered by the green tree
- T-5085 [FEATURE M, planned, 1 steps] Hook entry falls back to the green tree, not only HEAD
- T-5087 [FEATURE S, planned, 1 steps] Ship pushes only a tree every configured check passed
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx
## Close fields
CHANGELOG: Green ref: `sampo.greenref.mark` and `read` keep the last tree whose hook smoke passed in the local ref `refs/sampo/green/hook`, which no push carries and which refuses a sha the repo lacks (T-5082).
TITLE: Green ref: the last tree whose hook smoke passed (T-5082)
LESSON: A ref that must stay local goes outside refs/heads and refs/tags, and the test proves it with a real push of branches and tags to a bare remote, not by reading the name.
NUMBERS: none: a new local ref helper, no metric moves
DOCS: MASTER.md (one lib-module bullet), docs/map/files-lib-5.md (the fmgreenref line)
## Measurements
none: a new local ref helper, no metric moves
## Lessons
- A ref that must stay local goes outside refs/heads and refs/tags, and the test proves it with a real push of branches and tags to a bare remote, not by reading the name.
## Files touched
- plugin/tests/test_greenref.py
- plugin/lib/sampo/greenref.py
- plugin/lib/fmgreenref.py
- docs/map/files-lib-5.md
- MASTER.md
