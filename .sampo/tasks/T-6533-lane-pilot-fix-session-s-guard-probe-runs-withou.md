---
id: T-6533
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-25T20:41:19Z
updated: 2026-11-26T08:45:03Z
asked: derived
builder_model: haiku
lane_branch: worktree-agent-ab70f6282036cab9f
base: cf9751cfdebaadfe1c91ef7c7096b90f90abcd22
base_tree: d38768502c66f51386d3dbdfbc5288a1f90e92fc
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T20:43:13Z
plan0_scope: []
pilot_for: 2026-11-25T21:18:54Z
review_tree: 912991a8d6d9
reviewed_tip: 4b1f4bbdfd3c97be3b6c1a01cd1b81f943d8aa28
ptier: small
ptier_why: claimed S
accepted_tip: 4b1f4bbdfd3c97be3b6c1a01cd1b81f943d8aa28
accepted_at: 1795641552.6
pilot_outcome: changes
pilot_done_for: 2026-11-25T21:18:54Z
pilot_done_tip: 3954ad46d4eff59411f1a6b36263fd6b37e09cc0
lane_stop: merged 2026-11-25T21:26:05Z
builder_returned: 2026-11-25T21:18:54Z
pilot_tip: 3954ad46d4eff59411f1a6b36263fd6b37e09cc0
pilot_code: f75f65affe82
pilot_ok: [adversary:3954ad46d4eff59411f1a6b36263fd6b37e09cc0]
changes_asked: lane-pilot
changes_asked_at: 2026-11-25T21:25:12Z
changes_asked_tree: 912991a8d6d9
verified: strong
---
# Lane pilot fix session's guard probe runs without FOREMAN_DRIVE_TASK, so it falls to dontAsk and every lane edit under ~/.claude is refused
## Raw request
> Lane pilot fix session's guard probe runs without FOREMAN_DRIVE_TASK, so it falls to dontAsk and every lane edit under ~/.claude is refused
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the fix-session probe (_fix_mode -> pilotsig._permission_mode/_guard_denies/_claude_env) runs with FOREMAN_DRIVE_TASK=tid, so a done unlanded lane under a Claude folder gets bypassPermissions; without the drive task or for another lane it still gets dontAsk — verify with `python3 plugin/tests/run.py test_lanepilot_fix -k fix_mode`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red test: _fix_mode on a done lane under a Claude-folder fixture returns dontAsk today because the probe's in-lane Write is denied (no active task; the probe env lacks FOREMAN_DRIVE_TASK). Evidence: T-5088 re-pilot 2026-11-25 14:40, fix session refused 'permission mode don't ask'
2. [x] Fix: thread tid through _fix_mode -> _permission_mode/_guard_denies/_guard_answer -> _claude_env (optional drive_task arg, set FOREMAN_DRIVE_TASK); fix_argv/_fix_session_env pass b.id; resolver and review callers unchanged
## Resume here
<!-- auto -->
- 2026-11-25T21:14:13Z steps 2/2 done
- git: worktree-agent-ab70f6282036cab9f; 4 uncommitted: plugin/lib/sampo/hooks.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/tests/test_fast_equiv.py, plugin/tests/test_hooks.py
- touched since last checkpoint: plugin/tests/test_hooks.py, plugin/tests/test_fast_equiv.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/lib/sampo/hooks.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k fix_mode` → ✗ exit 1 · run.py: no test matches test_lanepilot_fix with -k fix_mode; did you mean -k FixModelEscalation? [ran] [world c30dcdb9a4] (2026-11-25T20:41:33Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k fix_mode` → ✗ exit 1 · Ran 3 tests in 9.0s (1 jobs, 16 at a time; slowest: FixMode 2s; cpu 6.1 s) / FAILED (1 classes: test_lanepilot_fix.FixMode) [ran] [tree 6588254aa15e] [world c30dcdb9a4] (2026-11-25T20:43:35Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k fix_mode` → ✗ exit 1 · Ran 3 tests in 4.5s (1 jobs, 16 at a time; slowest: FixMode 2s; cpu 2.1 s) / FAILED (1 classes: test_lanepilot_fix.FixMode) [ran] [tree b23450f6cb60] [world c30dcdb9a4] (2026-11-25T20:44:03Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k fix_mode` → ✗ exit 1 · Ran 3 tests in 6.5s (1 jobs, 16 at a time; slowest: FixMode 1s; cpu 2.2 s) / FAILED (1 classes: test_lanepilot_fix.FixMode) [ran] [tree 07ccf719001f] [world c30dcdb9a4] (2026-11-25T20:44:16Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k fix_mode` → ✗ exit 1 · Ran 3 tests in 3.7s (1 jobs, 16 at a time; slowest: FixMode 1s; cpu 2.0 s) / FAILED (1 classes: test_lanepilot_fix.FixMode) [ran] [tree d754878fc635] [world c30dcdb9a4] (2026-11-25T20:44:52Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k fix_mode` → ✗ exit 1 · Ran 3 tests in 3.6s (1 jobs, 16 at a time; slowest: FixMode 1s; cpu 1.9 s) / FAILED (1 classes: test_lanepilot_fix.FixMode) [ran] [tree 66d5de924af6] [world c30dcdb9a4] (2026-11-25T20:46:06Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k fix_mode` → ✗ exit 1 · Ran 3 tests in 8.0s (1 jobs, 16 at a time; slowest: FixMode 3s; cpu 3.5 s) / FAILED (1 classes: test_lanepilot_fix.FixMode) [ran] [tree 435ffa8b64da] [world c30dcdb9a4] (2026-11-25T20:46:17Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k fix_mode` → ✗ exit 1 · Ran 3 tests in 7.3s (1 jobs, 16 at a time; slowest: FixMode 3s; cpu 3.5 s) / FAILED (1 classes: test_lanepilot_fix.FixMode) [ran] [tree 435ffa8b64da] [world c30dcdb9a4] (2026-11-25T20:46:35Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k fix_mode` → ✗ exit 1 · Ran 3 tests in 4.7s (1 jobs, 16 at a time; slowest: FixMode 2s; cpu 2.4 s) / FAILED (1 classes: test_lanepilot_fix.FixMode) [ran] [tree 40ab69df158e] [world c30dcdb9a4] (2026-11-25T20:46:45Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k fix_mode` → exit 0 · Ran 3 tests in 3.3s (1 jobs, 16 at a time; slowest: FixMode 2s; cpu 2.5 s) / OK [ran] [tree 8110dd00845b] [world c30dcdb9a4] (2026-11-25T20:48:16Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_fix -k fix_mode` → exit 0 · Ran 3 tests in 3.3s (1 jobs, 16 at a time; slowest: FixMode 2s; cpu 2.5 s) / OK [ran] [tree 8110dd00845b] [world c30dcdb9a4] (2026-11-25T20:48:16Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k fix_mode` → exit 0 · Ran 3 tests in 3.3s (1 jobs, 16 at a time; slowest: FixMode 2s; cpu 2.5 s) / OK [ran] [tree 8110dd00845b] [world c30dcdb9a4] (2026-11-25T20:53:15Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix -k fix_mode` → exit 0 · Ran 3 tests in 3.3s (1 jobs, 16 at a time; slowest: FixMode 2s; cpu 2.5 s) / OK [ran] [tree 8110dd00845b] [world c30dcdb9a4] (2026-11-25T20:53:15Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 8110dd00845b] (2026-11-25T20:55:12Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8110dd00845b] (2026-11-25T20:55:12Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d0ac32db902f] (2026-11-25T21:12:36Z)
- (audit adversary) `two fm-reviewer passes (e1374491, 03b40865a) plus the automated security review; read widening, sampo-fast read bypass, brace/tilde glob escapes and over-broad briefs fixed in 03b40865a and 4b1f4bbdf with tests` → fixed; residuals filed as T-6535 [tree 767ab4e35130] (2026-11-25T21:19:11Z)
- (audit intent) `fm-reviewer: probe env matches the session env, bypass only for the drive task's own done lane, dontAsk otherwise` → met [tree 767ab4e35130] (2026-11-25T21:19:11Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 767ab4e35130] (2026-11-25T21:23:55Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 767ab4e35130] (2026-11-25T21:23:56Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 912991a8d6d9] (2026-11-25T21:29:46Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 912991a8d6d9] (2026-11-25T21:29:46Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k fix_mode` → exit 0 · Ran 3 tests in 3.3s (1 jobs, 16 at a time; slowest: FixMode 2s; cpu 2.5 s) / OK [ran] [tree 00947a2732b0] [world c30dcdb9a4] (2026-11-25T21:33:36Z)
- (audit self) `two adversary reviews plus the automated security review of 03b40865a and 4b1f4bbdf; HeadlessReadScope, DriveTaskEnv, FixMode and the fast-equivalence test green` → no findings [tree 00947a2732b0] (2026-11-25T21:33:36Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 912991a8d6d9] (2026-11-25T22:26:33Z)
## Log
- 2026-11-25T20:41:19Z created
- 2026-11-25T20:41:26Z set priority=urgent
- 2026-11-25T20:41:40Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6533.builder.md
- 2026-11-25T20:43:13Z focused
- 2026-11-25T20:43:13Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T20:43:20Z focused
- 2026-11-25T21:01:44Z merged worktree-agent-ab70f6282036cab9f in merge train
- 2026-11-25T21:12:37Z lane pilot: tip moved during review (lane was at 03b40865a018, now 03b40865a018); nothing accepted, rerun the pilot
- 2026-11-25T21:26:05Z merged worktree-agent-ab70f6282036cab9f in merge train
- 2026-11-25T21:29:47Z lane pilot: changes needed: intent, adversary, operator after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T21:33:45Z affected tests waived: the land train ran the gates at merge eb2bd4a86
- 2026-11-25T21:33:48Z done
- 2026-11-26T08:45:03Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ab70f6282036cab9f (branch worktree-agent-ab70f6282036cab9f kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6229 [FIX S, done, 2 steps] Pilot fix rounds can never edit a lane under ~/.claude: fix_rules denies Edit/Write on… — lesson: A deny rule must cover what it names: wid…
- T-6238 [FEATURE M, active, 3 steps] A pilot fix session for task X is refused edits on symbols leased by task X itself…
- T-5889 [SECURITY M, planned, 4 steps] Headless pilot runs can't edit any file in this repo: claude -p runs with --permission-mode acceptEdits, and the whole repo lives u…
- decision 2026-11-16: [costly] T-4758 (unread scripts refused) stays out of the trunk until the guard's script parse is near-linear: its builder measured 1.9 s CPU at 4.7…
- the similar finished task took 2 steps
## Close fields
CHANGELOG: A lane pilot's fix session on a finished lane under a Claude folder now runs with its permission prompts skipped, because the guard probe gets the task's drive id, and every headless pilot session reads only its lane, its scratch folder and its own task's briefs: the guard refuses out-of-lane reads and brace or tilde globs, and the fast path hands pilot sessions to Python (T-6533).
TITLE: Lane pilot fix sessions edit finished lanes, with reads confined to the lane
LESSON: when a permission mode stops refusing reads, the check must move into the guard for every session that mode reaches, fast path included.
WHY-NOT-CAUGHT: the probe was tested only for active tasks; no test exercised what a bypass session could read.
## Why not caught
the probe was tested only for active tasks; no test exercised what a bypass session could read.
## Lessons
- when a permission mode stops refusing reads, the check must move into the guard for every session that mode reaches, fast path included.
## Files touched
- plugin/tests/test_lanepilot_fix.py
- plugin/lib/sampo/pilotsig.py
- plugin/lib/sampo/lanepilot.py
- plugin/tests/test_hooks.py
- plugin/tests/test_pilotsig.py
- plugin/lib/sampo/hooks.py
- .fm-scratch/commit-msg.txt
- plugin/tests/test_fast_equiv.py
- plugin/native/crates/sampo-fast/src/main.rs
