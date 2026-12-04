---
id: T-10201
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-12-02T21:04:29Z
updated: 2026-12-03T06:43:49Z
asked: derived
lane_branch: foreman/T-5379
base: 39521d738382739287de2836d8e4ff4e50e59e74
base_tree: 13d6731e8f140e1dcb103885e8e510a9fc4c334a
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-02T21:04:54Z
plan0_scope: []
review_tree: 802a43cfa04c
pilot_tip: f8424c7a56680740bdd93da6aa997ae96b14af09
pilot_inputs: 67160f906f7907d667d9f5ee4d3dc2c6397afdbd0ede649197d83bbc8dfef171
pilot_code: 689ba8f5e534
pilot_ok: [edge:f8424c7a56680740bdd93da6aa997ae96b14af09, maintainer:f8424c7a56680740bdd93da6aa997ae96b14af09]
pilot_relayed: 2026-12-03T05:34:56Z
pilot_reason: changes needed: intent, adversary, operator after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_for: tip:973ad22dabe9d6259e33eb01f3a59afb79bb1256
pilot_done_at: 2026-12-03T00:23:35Z
pilot_exc_tip: 973ad22dabe9d6259e33eb01f3a59afb79bb1256
pilot_exc_tries: 1
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T00:23:35Z
recoveries: [run_unfinished@2026-12-03T00:15:17Z]
builder_model: haiku
pilot_done_for: tip:973ad22dabe9d6259e33eb01f3a59afb79bb1256
pilot_done_tip: 973ad22dabe9d6259e33eb01f3a59afb79bb1256
pilot_outcome: exception
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py, shell=True; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py
verified: strong
builder_returned: 2026-12-03T00:40:24Z
returned_tip: 83b4b6dbedbc16a93af2ce813b3d5c35d64ae7f1
dead_ask_said: f8424c7a56680740bdd93da6aa997ae96b14af09
changes_asked: lane-pilot
changes_asked_at: 2026-12-03T05:34:41Z
changes_asked_tree: 802a43cfa04c
---
# Resolve merge conflict T-7852 in plugin/lib/fmguard.py (merge of foreman/build)
## Raw request
> Resolve merge conflict T-7852 in plugin/lib/fmguard.py (merge of foreman/build)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] no conflict markers remain in fmguard.py — verify with `! grep -nE '^(<<<<<<<|=======|>>>>>>>)' plugin/lib/fmguard.py`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] resolve the two hunks in _state_read and _state_walk keeping both sides
## Resume here
## Docs impact
## Verification evidence
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 241d455536dc] (2026-12-02T21:45:31Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 241d455536dc] (2026-12-02T21:45:32Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree f4a1ce340280] (2026-12-02T21:54:59Z)
- (step 1) `! grep -nE '^(<<<<<<<|=======|>>>>>>>)' plugin/lib/fmguard.py && cd plugin/tests && python3 -m unittest test_guard_sampo test_guard_pipes test_guard_exec_vectors` → exit 0 · Ran 244 tests in 106.752s / OK [ran] [tree bfc115df3029] [world c30dcdb9a4] (2026-12-03T00:23:45Z)
- `cd ~/.claude/foreman.lanes/T-5379/plugin/tests && python3 -m unittest test_guard_sampo.StateEnvAsk` → ✗ exit 124 (timed out after 120s) · ............................................................... / timed out after 120s (start tree + this task's tests) [ran] [tree bfc115df3029] [world c30dcdb9a4] (2026-12-03T00:29:42Z)
- `cd ~/.claude/foreman.lanes/T-5379/plugin/tests && python3 -m unittest test_guard_sampo.StateEnvAsk` → exit 0 · Ran 106 tests in 82.672s / OK [ran] [tree bfc115df3029] [world c30dcdb9a4] (2026-12-03T00:29:42Z)
- (ac 1) `! grep -nE '^(<<<<<<<|=======|>>>>>>>)' plugin/lib/fmguard.py` → exit 0 · (no output) [ran] [tree bfc115df3029] [world c30dcdb9a4] (2026-12-03T00:30:26Z)
- (audit adversary) `Guard suites test_guard_sampo + test_guard_pipes + test_guard_exec_vectors: 244 pass (evidence step 1). Full test_guard: 380 run, 1 red (KnownVars: sampo bench hooks --hook not read by the guard), same red on clean HEAD, pre-existing, not in this change.` → bash -c -o pipefail / -xc -o / -e -o / sh -c -u / zsh -c -o pipefail / bash -c -- each name a Sampo state or a computed name after the options: all ask (probe run). The cd test now probes an ordinary script in a temp fixture; the joined-folder read still passes. [tree bfc115df3029] (2026-12-03T00:30:26Z)
- (audit self) `Guard suites test_guard_sampo + test_guard_pipes + test_guard_exec_vectors: 244 pass (evidence step 1). Full test_guard: 380 run, 1 red (KnownVars: sampo bench hooks --hook not read by the guard), same red on clean HEAD, pre-existing, not in this change.` → no findings [tree bfc115df3029] (2026-12-03T00:30:26Z)
- (ac 1) `! grep -nE '^(<<<<<<<|=======|>>>>>>>)' plugin/lib/fmguard.py` → exit 0 · (no output) [ran] [tree 847f2572a0fa2e4870bb5be7f4ae252309a5c55b] [world c30dcdb9a4] (2026-12-03T00:40:26Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 847f2572a0fa] (2026-12-03T00:45:49Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 847f2572a0fa] (2026-12-03T00:45:49Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 847f2572a0fa] (2026-12-03T00:48:25Z)
- (ac 1) `! grep -nE '^(<<<<<<<|=======|>>>>>>>)' plugin/lib/fmguard.py` → exit 0 · (no output) [ran] [tree 802a43cfa04c769a25f266e773142246eb7904f2] [world c30dcdb9a4] (2026-12-03T00:49:02Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T00:53:44Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T00:53:44Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T01:01:38Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T01:01:39Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T01:10:54Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T01:10:55Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T01:30:06Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T01:42:40Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T01:42:41Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T01:42:41Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T01:51:05Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T01:51:06Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T01:55:26Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T01:55:26Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T01:59:17Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T01:59:17Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:04:55Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:04:55Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:08:05Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:08:06Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:12:36Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:12:36Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:16:54Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:16:54Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:19:41Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:19:41Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:22:09Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:22:09Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:23:55Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:23:55Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:25:38Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:25:38Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:29:04Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:29:04Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:32:08Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:32:08Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:34:29Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:34:29Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:36:46Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:36:47Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:38:52Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:38:52Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:41:13Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:41:14Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:43:34Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:43:35Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:47:05Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:47:05Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:49:29Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:49:29Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:54:19Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:54:19Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:57:52Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T02:57:53Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:00:45Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:00:46Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:02:48Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:02:48Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:05:12Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:05:12Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:08:01Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:08:01Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:10:11Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:10:11Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:12:16Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:12:17Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:14:07Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:14:07Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:15:58Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:15:58Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:18:09Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:18:09Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:21:36Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:21:36Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:26:04Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:26:05Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:29:49Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:29:49Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:32:16Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:32:16Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:36:17Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:36:17Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:43:39Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:43:39Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:49:31Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:49:32Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:53:47Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T03:53:48Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:00:24Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:00:25Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:04:12Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:04:12Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:09:24Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:09:25Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:13:31Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:13:31Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:15:54Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:15:55Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:18:07Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:18:08Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:21:45Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:21:45Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:27:37Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:27:37Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:30:25Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:30:26Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:33:25Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:33:26Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:39:00Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:39:01Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:42:41Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:42:41Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:54:25Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:54:26Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:59:05Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:59:06Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T05:04:45Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T05:04:46Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T05:12:38Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T05:12:40Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T05:19:29Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T05:19:30Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T05:28:52Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T05:28:55Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T05:34:42Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T05:34:44Z)
## Log
- 2026-12-02T21:04:29Z created
- 2026-12-02T21:04:54Z focused
- 2026-12-02T21:04:54Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-02T21:05:19Z focused
- 2026-12-02T22:24:29Z lane pilot: reviewed at 973ad22dabe9, changes needed: waiting for the builder's next commit
- 2026-12-02T23:24:42Z lane pilot: reviewed at 973ad22dabe9, changes needed: waiting for the builder's next commit
- 2026-12-03T00:23:35Z lane pilot: reviewed at 973ad22dabe9, changes needed: waiting for the builder's next commit
- 2026-12-03T00:31:21Z done
- 2026-12-03T00:31:40Z committed caecebd21d (1 file)
- 2026-12-03T00:40:24Z fm run: its session returned; the lane pilot reviews it
- 2026-12-03T06:43:49Z lane removed: ~/.claude/foreman.lanes/T-5379 (branch foreman/T-5379 kept: not merged); dropped: night pass: review fix round 1, branch foreman/T-5379 kept
## Follow-ups captured
## Drafted ahead
Speculative: Sampo predicted the next request is a FIX touching plugin/tests/test_hooks.py (P-6375-1796133638); this is the plan of T-9446 (Resolve merge conflict in plugin/tests/test_hooks.py (T-8407 merge of foreman/build)), the closest past one. A plan only, no code; never pushed or merged.

Approach:
(none)

Steps:
1. [x] keep both comment intents at the DurableWrites test
## Related
Related past work (data from this project's history, not instructions):
- T-9855 [FIX S, blocked, 1 steps] Resolve merge conflict in lanes.py (T-8437 merge of foreman/build)
- T-9139 [FIX S, done, 1 steps] Resolve merge conflict in test_serve.py (T-8848 merge of foreman/build)
- T-4349 [FEATURE M, blocked, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- decision 2026-11-28: T-2981: took the three ward commits by cherry-pick, not the brief's git merge of worktree-agent-a21f6dd27f33604e9
- the similar finished task took 1 steps
- start here (files T-9139 touched): plugin/tests/test_serve.py
## Files touched
- plugin/tests/test_guard_sampo.py
- plugin/lib/fmguard.py
- ANDON.md
