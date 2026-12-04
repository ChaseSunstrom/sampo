---
id: T-8146
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/fmguard.py, plugin/tests/test_guard_exec_vectors.py, plugin/tests/fixtures/guard_evasions.jsonl, plugin/tests/test_guard_evasions.py, plugin/tests/test_leftover_procs.py]
depends_on: []
source: user
created: 2026-11-29T18:24:50Z
updated: 2026-12-02T01:40:27Z
asked: derived
base_note: Calibration: this plan states Choice 60% where FIX M closes (408) held on the first finish 91% of the time: 31 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
lane: ~/.claude/foreman.lanes/T-6625
lane_branch: foreman/T-6625
base: 453d31e39396ced2491b63ecaab9dd3a4672ebec
base_tree: 7bf1b4fd9f0466423c6339bca94617ed547de259
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T18:25:25Z
plan0_scope: []
plan_verify: [python3 plugin/tests/run.py test_guard_exec_vectors, python3 plugin/tests/run.py test_guard_evasions, python3 plugin/tests/run.py test_leftover_procs]
lane_started: 2026-11-29T18:26:17Z
pilot_for: tip:d7218bb8a4af2c93f4d4fa0416d131fd9bec44db
review_tree: ed7b21f9b2e7
pilot_tip: 9e0618d448ddc8973c5c630f304aa921c7c26013
pilot_inputs: 4cd6e6168dd198174badbfb219c0a6ff9d9b5f3358c4f853af377221075445da
pilot_code: 726a5b58a5c8
pilot_ok: [intent:9e0618d448ddc8973c5c630f304aa921c7c26013, operator:9e0618d448ddc8973c5c630f304aa921c7c26013, maintainer:9e0618d448ddc8973c5c630f304aa921c7c26013]
changes_asked: lane-pilot
changes_asked_at: 2026-11-30T05:30:07Z
changes_asked_tree: ed7b21f9b2e7
pilot_reason: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
pilot_done_at: 2026-12-01T03:30:17Z
pilot_exc_tip: d7218bb8a4af2c93f4d4fa0416d131fd9bec44db
pilot_exc_tries: 1
pilot_exc_code: c6d3dc977504
pilot_exc_at: 2026-12-01T22:07:20Z
inferred_deps: [T-6625]
inferred_why: T-6625: named in its request
pilot_done_for: tip:d7218bb8a4af2c93f4d4fa0416d131fd9bec44db
pilot_done_tip: d7218bb8a4af2c93f4d4fa0416d131fd9bec44db
pilot_outcome: exception
parked_tip: d7218bb8a4af2c93f4d4fa0416d131fd9bec44db
parked_for: T-9537
dead_ask_said: 3067b9d93f797d3318d592bda8b649af81584a7d
recoveries: [run_unfinished@2026-12-01T18:28:17Z, run_unfinished@2026-12-02T00:30:52Z]
builder_model: haiku
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_exec_vectors.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard_exec_vectors.py
verified: strong
builder_returned: 2026-12-02T01:39:45Z
returned_tip: 3067b9d93f797d3318d592bda8b649af81584a7d
lane_passed: {"tree": "86b225dd50ec8a05e12357a68099b5aff642f62c", "cmds": ["python3 -m unittest discover -s plugin/tests -p test_guard_exec_vectors.py"]}
---
# Fix review findings on the heredoc, exec and /proc guard (T-6625 review)
## Raw request
> Fix review findings on the heredoc, exec and /proc guard (T-6625 review)
## Interpretation
Reading 1: fix each of the 9 review findings on T-6625 in the guard's heredoc, exec and /proc checks, with a test each, and keep the T-3205/T-4740 intent. Reading 2 (ruled out): redo the whole T-6625 change. Reading 1 is the smaller correct fix; the branch already holds the T-6625 design.
## Assumptions (confidence)
## Acceptance criteria
- [x] the guard exec-vector module passes — verify with `python3 -m unittest discover -s plugin/tests -p test_guard_exec_vectors.py`
## Non-goals
## Approach (options → choice → why)
1) Fix each heredoc finding in _python_units and the python run regex (flags, env, unquoted body). likely outcome: the new heredoc unit tests pass.
2) Fix exec findings in _reaches_builtins, _open_names and _runs_unknown_code (pipe exemption, unparseable exec). fails if: a legit literal exec is refused; likely outcome: the literal tests stay green.
3) Add an AST /proc check that evaluates names and escapes. fails if: it over-refuses /proc/cpuinfo; likely outcome: the proc-safe test stays green.
4) use what exists: reuse _proc_secret_text and _open_callee rather than new parsers. likely outcome: a smaller diff with no new parser; fails if: a reused helper misses a case, which the tests would show.
5) do less: only the reviewer's cases; the two LOW scope items go to the main thread. likely outcome: the lowest-risk diff, with the scope items reported.
Choice 1 (60%): the 4-step fix, with 4 as the reuse rule and 5 for the two LOW scope items.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard_sampo.py, plugin/tests/test_guard.py, plugin/lib/sampo/hooks.py, CHANGELOG.md, plugin/tests/test_guard_overrefusal.py; past FIXes T-3538.
## Execution prompt
## Steps
1. [x] fix each review finding, test first, in plugin/lib/fmguard.py and plugin/tests/test_guard_exec_vectors.py
## Resume here
<!-- auto -->
- 2026-12-02T00:56:40Z steps 1/1 done
- git: foreman/T-6625; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_guard_exec_vectors.py, plugin/lib/fmguard.py
## Docs impact
none
## Verification evidence
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 8e9b03a2ce52] (2026-11-29T19:34:34Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 8e9b03a2ce52] (2026-11-29T19:34:34Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree a8b5cef7b6b4] (2026-11-29T19:44:08Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ed7b21f9b2e7] (2026-11-30T05:36:47Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree ed7b21f9b2e7] (2026-11-30T05:36:47Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree ed7b21f9b2e7] (2026-11-30T05:36:48Z)
- (step 1) `python3 plugin/tests/run.py test_guard_exec_vectors` → exit 0 · Ran 1 tests in 22.6s (1 jobs, 16 at a time; slowest: ScriptHook 1s; cpu 20.2 s); 157 more green in the cache / OK [ran] [tree c46db1ffa39d] [world c30dcdb9a4] (2026-11-30T17:38:42Z)
- (step 1) `python3 -m unittest discover -s plugin/tests -p test_guard_exec_vectors.py` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-2969870-3904e2n_/.runlock' mode='w' encoding='UTF-8'> [ran] [tree d51a90d090e1] [world c30dcdb9a4] (2026-12-01T19:05:59Z)
- `python3 plugin/tests/run.py test_guard_exec_vectors` → ✗ exit 1 · not run class: test_guard_exec_vectors.DeepConcatenationIsRefused / not run class: test_guard_exec_vectors.ReviewRoundOneFindings (start tree + this task's tests) [ran] [tree d51a90d090e1] [world c30dcdb9a4] (2026-12-01T19:08:26Z)
- `python3 plugin/tests/run.py test_guard_exec_vectors` → exit 0 · Ran 0 tests in 14.3s (0 jobs, 14 at a time; slowest: ; cpu 11.7 s); 163 more green in the cache / OK [ran] [tree d51a90d090e1] [world c30dcdb9a4] (2026-12-01T19:08:26Z)
- (step 1) `python3 -m unittest plugin.tests.test_guard_exec_vectors -k ExecOpen -k ComputedPath` → exit 0 · Ran 36 tests in 4.4s (7 jobs, 14 at a time; slowest: ComputedPathFoundByAst 0s, ExecOpenRunFlagsPipesAndParses 0s, ComputedPathAliasedOpeners 0s; cpu 2.5 s) / OK [ran] [tree d51a90d090e1] [world c30dcdb9a4] (2026-12-01T19:08:39Z)
- (ac 1) `python3 -m unittest discover -s plugin/tests -p test_guard_exec_vectors.py 2>&1 | tail -6` → exit 0 · Ran 163 tests in 44.287s / OK [ran] [tree 15289f3fbc32] [world c30dcdb9a4] (2026-12-02T00:55:39Z)
- (ac 1) `python3 -m unittest discover -s plugin/tests -p test_guard_exec_vectors.py` → exit 0 · Ran 163 tests in 44.765s / OK [ran] [tree 15289f3fbc32] [world c30dcdb9a4] (2026-12-02T00:57:11Z)
- (audit intent) `Ran test_guard_exec_vectors (141 OK), test_guard_evasions (37 OK), test_leftover_procs (80 OK), criterion 1 unittest discover test_guard_exec_vectors (163 OK). Heredoc regex checked against the bypass vectors: <<END-X, <<END.1, <<"EOF"x, <<EOF-, <<<EOF no longer start a body; valid heredocs (;, |, >, <<-, quoted) still do.` → fixes the review finding that a marker suffix hid later lines from the guard [tree 15289f3fbc32] (2026-12-02T00:57:11Z)
- (audit edge) `Ran test_guard_exec_vectors (141 OK), test_guard_evasions (37 OK), test_leftover_procs (80 OK), criterion 1 unittest discover test_guard_exec_vectors (163 OK). Heredoc regex checked against the bypass vectors: <<END-X, <<END.1, <<"EOF"x, <<EOF-, <<<EOF no longer start a body; valid heredocs (;, |, >, <<-, quoted) still do.` → <<< herestring and whole-word markers covered by HeredocMarkerEdges [tree 15289f3fbc32] (2026-12-02T00:57:11Z)
- (audit adversary) `Ran test_guard_exec_vectors (141 OK), test_guard_evasions (37 OK), test_leftover_procs (80 OK), criterion 1 unittest discover test_guard_exec_vectors (163 OK). Heredoc regex checked against the bypass vectors: <<END-X, <<END.1, <<"EOF"x, <<EOF-, <<<EOF no longer start a body; valid heredocs (;, |, >, <<-, quoted) still do.` → marker-suffix bypass blocked; unreadable markers fail closed [tree 15289f3fbc32] (2026-12-02T00:57:11Z)
- (ac 1) `python3 -m unittest discover -s plugin/tests -p test_guard_exec_vectors.py` → exit 0 · Ran 163 tests in 38.750s / OK [ran] [tree 86b225dd50ec8a05e12357a68099b5aff642f62c] [world c30dcdb9a4] (2026-12-02T01:40:27Z)
## Log
- 2026-11-29T18:24:50Z created
- 2026-11-29T18:25:25Z focused
- 2026-11-29T18:25:25Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T18:25:27Z planning pass: scope plugin/lib/fmguard.py, plugin/tests/test_guard_exec_vectors.py, plugin/tests/fixtures/guard_evasions.jsonl, plugin/tests/test_guard_evasions.py, plugin/tests/test_leftover_procs.py
- 2026-11-29T18:25:48Z focused
- 2026-11-29T18:26:08Z focused
- 2026-11-29T19:44:11Z lane pilot: changes needed: intent, adversary, edge, operator after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-29T19:54:06Z lane pilot: reviewed at 9e0618d448dd, changes needed: waiting for the builder's next commit
- 2026-11-29T20:51:30Z lane pilot: reviewed at 9e0618d448dd, changes needed: waiting for the builder's next commit
- 2026-11-29T21:52:30Z lane pilot: reviewed at 9e0618d448dd, changes needed: waiting for the builder's next commit
- 2026-11-30T03:37:01Z lane pilot: reviewed at 9e0618d448dd, changes needed: waiting for the builder's next commit
- 2026-11-30T04:27:12Z lane pilot: reviewed at 9e0618d448dd, changes needed: waiting for the builder's next commit
- 2026-11-30T05:23:28Z lane pilot: reviewed at 9e0618d448dd, changes needed: waiting for the builder's next commit
- 2026-11-30T06:17:47Z lane pilot: reviewed at 9e0618d448dd, changes needed: waiting for the builder's next commit
- 2026-11-30T07:08:34Z lane pilot: reviewed at 9e0618d448dd, changes needed: waiting for the builder's next commit
- 2026-11-30T08:04:41Z lane pilot: reviewed at 9e0618d448dd, changes needed: waiting for the builder's next commit
- 2026-11-30T12:15:38Z lane pilot: reviewed at 9e0618d448dd, changes needed: waiting for the builder's next commit
- 2026-11-30T14:29:36Z lane pilot: reviewed at 9e0618d448dd, changes needed: waiting for the builder's next commit
- 2026-11-30T16:25:26Z lane pilot: reviewed at 9e0618d448dd, changes needed: waiting for the builder's next commit
- 2026-11-30T18:32:36Z lane pilot: the self-change gate holds it: guard: python3 - <<'EOF' def edit(p, old, new): s=open(p).read(); assert s.count(old)==1, old[:60]; open(p…: base system, branch allow; guard: cd ~/.claude/foreman.lanes/T-8300 && python3 - <<'EOF' def edit(p, old, new): s=open(p).r…: base system, branch allo
- 2026-11-30T19:11:49Z blocked: its builder stopped with nothing running in its lane for 0.9 h and never returned (its andon: # ANDON: T-6625 review finding "intent MEDIUM: non-stdlib import refused as core"); its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-11-30T19:23:24Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-11-30T20:51:06Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T00:13:04Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T01:36:25Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T03:30:17Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T18:02:53Z unblocked: its builder process died, not a code failure: retry
- 2026-12-01T18:59:37Z focused
- 2026-12-01T19:08:32Z scope: plugin/lib/sampo/lanes.py + plugin/tests/test_lanes.py (c3b5f3145b) fix the lane-start wedge that stalled this lane's builder (andon); ANDON.md is not in the tree (an older lane commit's)
- 2026-12-01T19:20:52Z scope: plugin/lib/sampo/hooks.py _loop_text takes the same heredoc marker bounds as fmguard (sibling of the adversary finding: <<END-X / <<< made every later line a body)
- 2026-12-02T00:57:50Z done
- 2026-12-02T00:58:04Z committed 8103fb0a09 (1 file)
- 2026-12-02T01:39:45Z fm run: its session returned; the lane pilot reviews it
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3538 [FIX M, active, 3 steps] Interpreter-code-driving-fm fired 16 times, 10 on a heredoc fed to python whose string… — lesson: The first loosening was too loose; the …
- T-3350 [FIX S, done, 1 steps] State writes give up after 5 s with 'lock busy' (core.py:1181 timeout, cli.py:8782-8786… — lesson: When a stale lane touches a function tru…
- T-6625 [SECURITY M, done, 2 steps] Batch: Guard: _proved_writes trusts exec(open(…; Guard follow-ups from T-4736's review: … — lesson: a check keyed on exec-call nodes m…
- decision 2026-11-27: T-4240: the guard's FM_CMD_FLAGS stays the guard's own table; the new inventory test cross-checks it against the parser walk, instead of generating …
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/fmguard.py, plugin/tests/test_guard_exec_vectors.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: the review found it; HeredocMarkerEdges now pins it
## Lessons
- A heredoc marker must be the whole shell word; a looser identifier-run regex hides every later line from the guard.
## Files touched
- plugin/tests/test_guard_exec_vectors.py
- plugin/lib/fmguard.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lanes.py
