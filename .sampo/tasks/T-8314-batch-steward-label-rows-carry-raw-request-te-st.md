---
id: T-8314
type: SECURITY
tier: L
status: blocked
priority: urgent
scope: [plugin/lib/fmguard.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/steward_dup.py, plugin/tests/test_guard_hardening.py]
depends_on: []
source: discovered
created: 2026-11-29T23:25:47Z
updated: 2026-12-03T12:51:30Z
asked: derived
batch: [T-6499, T-7435, T-7982, T-8085, T-8217, T-8218, T-8219]
inferred_deps: [T-7914, T-8155]
inferred_why: T-7914: named in its request; T-8155: named in its request
rival_at: 2026-12-01T19:43:37Z
rival_split: true
planned_by: run-plan
lane_branch: foreman/T-8314
base: e6dead9ee54c05e134ab992639251080655773b3
base_tree: fce5fd5747e6e3dfa42b8ca4fac8c87dc3b28111
plan0_at: 2026-12-02T02:18:14Z
plan0_scope: [plugin/lib/fmguard.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/steward_dup.py, plugin/tests/test_guard_hardening.py]
builder_model: haiku
review_tree: e70c0c38d822
pilot_tip: 6e16ceaadbae9f18ec547c490204cc9326ab46c7
pilot_inputs: 566e9b554d8669da66f23e93de3ccd1fca932d8781850cb80fd459c2ed3ea3a3
pilot_code: 953cd67d7267
pilot_ok: [edge:6e16ceaadbae9f18ec547c490204cc9326ab46c7, operator:6e16ceaadbae9f18ec547c490204cc9326ab46c7]
changes_asked: lane-pilot
changes_asked_at: 2026-12-02T03:08:57Z
changes_asked_tree: e70c0c38d822
pilot_reason: reviewed at 6e16ceaadbae, changes needed: waiting for the builder's next commit
recoveries: [run_unfinished@2026-12-02T03:18:25Z, run_unfinished@2026-12-02T17:14:57Z]
run_kept: ~/.claude/foreman.lanes/T-8314
pilot_for: tip:6e16ceaadbae9f18ec547c490204cc9326ab46c7
pilot_done_at: 2026-12-03T03:44:56Z
pilot_exc_tip: 6e16ceaadbae9f18ec547c490204cc9326ab46c7
pilot_exc_tries: 3
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T03:44:56Z
resume_model: sonnet
pilot_done_for: tip:6e16ceaadbae9f18ec547c490204cc9326ab46c7
pilot_done_tip: 6e16ceaadbae9f18ec547c490204cc9326ab46c7
pilot_outcome: exception
---
# Batch: Steward label rows carry raw request te…; steer-legacy.json deleted → first read …; Python3 -c CODE -m ruff skip…
## Raw request
> T-6499: SECURITY: steward label rows carry raw request text into a later model prompt (the T-4315 consumer): defang and cap it before any model prompt
> T-7435: SECURITY: steer-legacy.json deleted → first read reseals every pre-2026-11-17 steer row, quoted or not; fail closed on a missing seal (signed marker in the ledger). Found by T-4845 review (adversary)
> T-7982: SECURITY: python3 -c CODE -m ruff skips the installer check: _installer_argv finds no installer script, and the -m after the -c code is read as the checker module (fmguard.py ~12590). Found in review of T-7914; pre-existing.
> T-8085: SECURITY: the security hold passes a non-SECURITY lane whose worktree is gone (_security_reason returns '' when path is missing, lanes.py ~8591): with a stored tier not risky and a stamp at its tip, a sensitive diff lands without an adversary audit; fail closed when base and tip exist but the diff cannot be read
> T-8217: SECURITY: the state guard reads no script whose path is spelled with ~ or $HOME (bash ~/s.sh, bash $HOME/s.sh) and no script piped in (cat s.sh | bash); found in T-8155 review, present before its change (20d40050e8)
> T-8218: SECURITY: an absolute cd with a .. step (cd /x/link/.. && bash s.sh, after a symlink) is joined lexically, so the state guard reads the wrong folder; present before T-8155 (20d40050e8), which asks for the relative form
> T-8219: SECURITY: a script over _STATE_SCRIPT_MAX bytes whose FOREMAN_STATE= line sits past the cap is read only to the cap; present before T-8155
## Interpretation
Reading 1: one lane for the seven SECURITY members (T-6499, T-7435, T-7982, T-8085, T-8217, T-8218, T-8219), one plan read, one gate run, one review and one commit, each member keeping its own criteria and closed done in T-8314; the chosen reading, because all seven sit in the guard and lane-hold paths of plugin/lib/fmguard.py and plugin/lib/sampo/lanes.py. Reading 2: seven separate lanes; ruled out because each pays its own gate run and adversary review, and the guard fixes share the same reading code.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6499: steward label rows are defanged and capped before any model prompt — verify with `python3 plugin/tests/run.py test_guard_hardening -k steward_label_defang`
- [ ] T-7435: a missing steer-legacy.json seal fails closed on the first read — verify with `python3 plugin/tests/run.py test_guard_hardening -k steer_legacy_missing_seal`
- [ ] T-7982: python3 -c CODE -m ruff runs the installer check — verify with `python3 plugin/tests/run.py test_guard_hardening -k installer_python_c_ruff`
- [ ] T-8085: a non-SECURITY lane with a missing worktree is held when the diff cannot be read — verify with `python3 plugin/tests/run.py test_guard_hardening -k security_hold_missing_worktree`
- [ ] T-8217: the state guard reads scripts spelled with ~ or $HOME and scripts piped in — verify with `python3 plugin/tests/run.py test_guard_hardening -k guard_reads_tilde_script`
- [ ] T-8218: an absolute cd with a .. step after a symlink resolves to the real folder — verify with `python3 plugin/tests/run.py test_guard_hardening -k cd_dotdot_symlink`
- [ ] T-8219: a FOREMAN_STATE= line past _STATE_SCRIPT_MAX is judged, not skipped — verify with `python3 plugin/tests/run.py test_guard_hardening -k cap_tail_foreman_state`
## Non-goals
## Approach (options → choice → why)
1. Reuse what exists: extend the guard's own readers in plugin/lib/fmguard.py (the script reader bounded by _STATE_SCRIPT_MAX at line 8543 and read at lines 8759 and 9598, the installer lookup _installer_argv at line 13071, and the state-guard path join for cd) and add the failing tests to plugin/tests/test_guard_hardening.py, which already holds the guard hardening cases; fails if: a new case lands in another test file that the verify command does not run, so the gate passes without it. 2. Do less: fix only the fail-closed members (T-7435 missing steer-legacy seal, T-8085 hold on a missing worktree in lanes.py, T-8219 script past the cap) and defer the parser-spelling members (T-8217 ~ and $HOME, T-8218 cd with .. after a symlink, T-7982 python3 -c with -m ruff); likely outcome: the highest-impact gaps close, but the guard still misreads some script spellings and the leftovers stay open. 3. Each member as its own fix in its own function, shared reader first: first make the script reader fail closed on any unreadable or over-cap file (covers T-8219 and the reader side of T-8217), then resolve ~ and $HOME and the lexical cd join with os.path.realpath (T-8217, T-8218), then the installer argv (T-7982), then the lanes hold (T-8085), then the steward label defang and cap in steward_dup.py (T-6499) and the seal marker (T-7435); fails if: realpath changes how legitimate relative paths resolve and a previously allowed command is refused, which the full guard test run at close would catch late. Choice 3 (60%): one reader change covers two members and keeps every change inside the guard code path that already has tests; option 2 is the fallback if the reader change breaks the existing guard cases in the first step.
## Risks and rollback
The guard runs before every shell command in Sampo, so a fail-closed reader can refuse legitimate commands and block the whole queue; each change needs the existing guard cases (plugin/tests/test_guard*.py) to stay green. realpath resolution can disagree with bash for symlinked working directories. The lanes hold (T-8085) decides which lanes need an adversary audit, so a wrong fallback can either block good lanes or let a sensitive diff land unreviewed. The steward defang and cap (T-6499) change text sent to a model prompt and must keep the label readable. Rollback: revert the lane's merge commit; each member is a separate commit inside the batch so one member can be reverted alone.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/tests/test_guard.py, plugin/tests/test_guard_sampo.py, CHANGELOG.md, plugin/lib/sampo/train.py; past FIXes T-3538, T-5906, T-5907, T-6332, T-6548.
## Execution prompt
## Steps
1. [x] T-6499: defang and cap steward label rows in plugin/lib/sampo/steward_dup.py, test first
2. [x] T-7435: fail closed on a missing steer-legacy seal in plugin/lib/fmguard.py, test first
3. [x] T-7982: route python3 -c CODE -m ruff through _installer_argv in plugin/lib/fmguard.py, test first
4. [ ] T-8085: fail closed in the security hold in plugin/lib/sampo/lanes.py when base and tip exist but the diff cannot be read, test first
5. [ ] T-8217: read ~ and $HOME script paths and piped scripts in plugin/lib/fmguard.py, test first  <- CURRENT
6. [ ] T-8218: resolve the absolute cd .. join with realpath in plugin/lib/fmguard.py, test first
7. [ ] T-8219: judge the FOREMAN_STATE= line past _STATE_SCRIPT_MAX in plugin/lib/fmguard.py, test first
## Resume here
<!-- auto -->
- 2026-12-02T02:39:01Z step 4/7: T-8085: fail closed in the security hold in plugin/lib/sampo/lanes.py when base and tip exist but the diff cannot be read, test first
- git: foreman/T-8314; 2 uncommitted: plugin/lib/fmguard.py, plugin/tests/test_guard_hardening.py
- touched since last checkpoint: ~/.cache/t8314/probe_state.py, ~/.cache/t8314/probe_state2.py, plugin/lib/fmguard.py, plugin/tests/test_guard_hardening.py
## Docs impact
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_guard_hardening -k steward_label_defang 2>&1 | tail -15` → ✗ exit 1 · Ran 2 tests in 2.0s (1 jobs, 14 at a time; slowest: StewardLabelDefang 0s; cpu 1.3 s) / FAILED (1 classes: test_guard_hardening.StewardLabelDefang) [ran] [tree 7d1082fd1e39] [world c30dcdb9a4] (2026-12-02T02:22:17Z)
- (step 1) `python3 plugin/tests/run.py test_guard_hardening -k steward_label_defang` → exit 0 · Ran 2 tests in 22.2s (1 jobs, 14 at a time; slowest: StewardLabelDefang 0s; cpu 1.4 s; waited 20 s of 22 s wall for a slot (91%), 20 s summed over jobs) / OK [ran] [tree 388c1d73c4ab] [world c30dcdb9a4] (2026-12-02T02:23:16Z)
- (ac 3) `timeout 300 python3 plugin/tests/run.py test_guard_hardening -k installer_python_c_ruff 2>&1 | grep -E "^(FAIL|ERROR|AssertionError|OK|Ran)|unexpected|Error" | head -12` → exit 0 · Ran 1 tests in 21.1s (1 jobs, 14 at a time; slowest: InstallerArgv 12s; cpu 11.4 s; waited 7 s of 21 s wall for a slot (34%), 7 s summed over jobs) / OK [ran] [tree abd6313577c7] [world c30dcdb9a4] (2026-12-02T02:25:43Z)
- (step 2) `timeout 300 python3 plugin/tests/run.py test_guard_hardening -k installer_python_c_ruff 2>&1 | grep -E "^(FAIL|ERROR|AssertionError|OK|Ran)|unexpected|Error" | head -12` → exit 0 · Ran 1 tests in 21.1s (1 jobs, 14 at a time; slowest: InstallerArgv 12s; cpu 11.4 s; waited 7 s of 21 s wall for a slot (34%), 7 s summed over jobs) / OK [ran] [tree abd6313577c7] [world c30dcdb9a4] (2026-12-02T02:25:43Z)
- (ac 3) `python3 plugin/tests/run.py test_guard_hardening -k installer_python_c_ruff 2>&1 | tail -n 15` → exit 0 · Ran 1 tests in 15.7s (1 jobs, 14 at a time; slowest: InstallerArgv 13s; cpu 12.2 s) / OK [ran] [tree 438a44881fcf] [world c30dcdb9a4] (2026-12-02T02:28:54Z)
- (step 3) `python3 plugin/tests/run.py test_guard_hardening -k installer_python_c_ruff 2>&1 | tail -n 15` → exit 0 · Ran 1 tests in 15.7s (1 jobs, 14 at a time; slowest: InstallerArgv 13s; cpu 12.2 s) / OK [ran] [tree 438a44881fcf] [world c30dcdb9a4] (2026-12-02T02:28:54Z)
- (step 3) `python3 plugin/tests/run.py test_guard_hardening -k installer_python_c_ruff` → exit 0 · Ran 1 tests in 16.6s (1 jobs, 14 at a time; slowest: InstallerArgv 14s; cpu 12.0 s) / OK [ran] [tree 438a44881fcf] [world c30dcdb9a4] (2026-12-02T02:30:05Z)
- (step 3) `python3 plugin/tests/run.py test_guard_hardening -k installer_python_c_ruff` → exit 0 · Ran 1 tests in 18.9s (1 jobs, 14 at a time; slowest: InstallerArgv 17s; cpu 12.0 s) / OK [ran] [tree 0dc7329d9519] [world c30dcdb9a4] (2026-12-02T02:33:23Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e70c0c38d822] (2026-12-02T03:16:19Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e70c0c38d822] (2026-12-02T03:16:21Z)
## Log
- 2026-11-29T23:25:47Z created
- 2026-12-01T03:21:25Z set scope=['plugin/lib/fmguard.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/steward_dup.py', 'plugin/tests/test_guard_hardening.py']
- 2026-12-02T01:20:33Z planning pass: wrote dissent from one model call
- 2026-12-02T02:18:11Z lane: ~/.claude/foreman.lanes/T-8314 on foreman/T-8314
- 2026-12-02T02:18:14Z focused
- 2026-12-02T02:18:34Z focused
- 2026-12-02T04:27:40Z lane pilot: reviewed at 6e16ceaadbae, changes needed: waiting for the builder's next commit
- 2026-12-02T05:44:49Z lane pilot: reviewed at 6e16ceaadbae, changes needed: waiting for the builder's next commit
- 2026-12-02T06:44:33Z lane pilot: reviewed at 6e16ceaadbae, changes needed: waiting for the builder's next commit
- 2026-12-02T10:58:59Z lane pilot: reviewed at 6e16ceaadbae, changes needed: waiting for the builder's next commit
- 2026-12-02T13:55:04Z lane pilot: reviewed at 6e16ceaadbae, changes needed: waiting for the builder's next commit
- 2026-12-02T15:02:16Z lane pilot: reviewed at 6e16ceaadbae, changes needed: waiting for the builder's next commit
- 2026-12-02T16:23:50Z lane pilot: reviewed at 6e16ceaadbae, changes needed: waiting for the builder's next commit
- 2026-12-02T17:10:27Z lane pilot: reviewed at 6e16ceaadbae, changes needed: waiting for the builder's next commit
- 2026-12-02T19:28:21Z lane pilot: reviewed at 6e16ceaadbae, changes needed: waiting for the builder's next commit
- 2026-12-02T21:03:29Z lane pilot: reviewed at 6e16ceaadbae, changes needed: waiting for the builder's next commit
- 2026-12-02T22:24:37Z lane pilot: reviewed at 6e16ceaadbae, changes needed: waiting for the builder's next commit
- 2026-12-02T23:24:53Z lane pilot: reviewed at 6e16ceaadbae, changes needed: waiting for the builder's next commit
- 2026-12-03T00:23:43Z lane pilot: reviewed at 6e16ceaadbae, changes needed: waiting for the builder's next commit
- 2026-12-03T01:30:49Z lane pilot: reviewed at 6e16ceaadbae, changes needed: waiting for the builder's next commit
- 2026-12-03T03:44:56Z lane pilot: reviewed at 6e16ceaadbae, changes needed: waiting for the builder's next commit
- 2026-12-03T06:39:48Z lane removed: ~/.claude/foreman.lanes/T-8314 (branch foreman/T-8314 kept: not merged)
- 2026-12-03T12:51:30Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: a batch of seven independent security-hardening tickets, each a fail-closed or sanitize fix in an existing guard. The tickets are T-6499 (steward label defang and cap before the T-4315 consumer prompt), T-7435 (missing steer-legacy.json seal fails closed), T-7982 (`python3 -c CODE -m ruf…
- T-8217, T-8218 and T-8219 are one state-guard change: they share the script resolver in `fmguard.py` and the T-8155 change (20d40050e8), so they probably land together.
- Narrower: only the pre-existing bugs found in review (T-7982, T-8217, T-8218, T-8219) are meant, and the newer design items (T-6499, T-7435, T-8085) are tracked elsewhere.
- Literal reading: each ticket is a spec to implement exactly as titled. That includes the signed marker in the ledger for T-7435 and "fail closed when base and tip exist but the diff cannot be read" for T-8085. It does not mean a broader redesign of the guards.
Approaches:
- One commit per ticket, each with a regression test beside the existing guard tests (`plugin/tests/`). Start with the `fmguard.py` cluster (T-7982, T-8217, T-8218, T-8219), then `lanes.py` (T-8085), then the sealing and sanitizing work (T-7435, T-6499).
- In `fmguard.py`, replace the ad-hoc string handling with shell-aware tokenizing (`shlex`) and a single resolver. The resolver would run `expanduser` and `expandvars` on script paths, use `os.path.realpath` (not lexical `normpath`) for `cd` with `..`, treat `-c CODE` as consuming the next argument s…
- For T-8219, read the whole script, or scan lines with a bounded streaming read, and block when `FOREMAN_STATE=` can't be ruled out within the cap. That fails closed instead of reading only to the cap.
- For T-8085, in `_security_reason`, distinguish "no base/tip" (existing '' behaviour) from "base and tip exist but the diff is unreadable". Compute the diff from the git object store (`git diff base..tip` in the repo, not the worktree path) and return a hold reason if that also fails.
Failure modes:
- Fixing each shell form one at a time leaves further bypasses (`bash <(…)`, `source`, `sh -s <`, `env bash`, `cd -P`, quoted `~`), because the resolver stays a pattern list. The hardening has to cover the class, not the examples in the ticket.
- Switching to `realpath` makes the guard read the real folder, but a TOCTOU gap remains (the symlink changes between the guard's read and the execution). A path that doesn't exist yet at check time also needs a defined result, block or allow. If it is allowed, the guard is bypassed by a script creat…
- T-7435 fail-closed can lock out legitimate installs. Rows that predate the signed marker, or that already resealed after `steer-legacy.json` was deleted, would be rejected or silently re-trusted, and a migration or one-time signed backfill is needed. Rows from before 2026-11-17 and rows after it mu…
- Capping or defanging in T-6499 at the wrong layer: if it is applied only at display or at the one T-4315 call site, other prompt builders still read the raw row. Truncating in the middle of an escape sequence can also reintroduce the injection. Likewise for T-8085, blocking whenever the worktree is…
## Dissent
- [x] rival reading: Narrower: only the pre-existing bugs found in review (T-7982, T-8217, T-8218, T-8219) are meant, and the newer design items (T-6499, T-7435, T-8085) are tracked elsewhere. — answered: rejected: the narrower reading drops T-6499, T-7435, T-8085 and their SECURITY labels, but all seven are in the batch brief and each one is a fail-closed or defang requirement. Narrowing would leave …
- [x] rival reading: Literal reading: each ticket is a spec to implement exactly as titled. That includes the signed marker in the ledger for T-7435 and "fail closed when base and tip exist but the diff cannot be read" for T-8085. It does not mean a broader redesign of the guards. — answered: adopted: the ticket titles are the specs, so T-7435 gets the signed marker in the ledger and T-8085 fails closed when base and tip exist but the diff cannot be read. The change stays inside the guard…
- [x] rival approach: One commit per ticket, each with a regression test beside the existing guard tests (`plugin/tests/`). Start with the `fmguard.py` cluster (T-7982, T-8217, T-8218, T-8219), then `lanes.py` (T-8085), then the sealing and sanitizing work (T-7435, T-6499). — answered: rejected: the batch brief asks for one lane, one gate run, one review and one commit. Per-ticket commits would split a single review of the shared guard reader. The ordering from this rival is kept i…
- [x] rival approach: In `fmguard.py`, replace the ad-hoc string handling with shell-aware tokenizing (`shlex`) and a single resolver. The resolver would run `expanduser` and `expandvars` on script paths, use `os.path.realpath` (not lexical `normpath`) for `cd` with `..`, treat `-c CODE` as consuming the next argument s… — answered: rejected: a full shlex rewrite of the guard parser would widen the change well past the seven members and risks regressions in guard cases that already have tests. The shared resolver idea is kept in…
- [x] rival approach: For T-8085, in `_security_reason`, distinguish "no base/tip" (existing '' behaviour) from "base and tip exist but the diff is unreadable". Compute the diff from the git object store (`git diff base..tip` in the repo, not the worktree path) and return a hold reason if that also fails. — answered: adopted: distinguishing a missing worktree from an unreadable diff is the only way to meet the T-8085 wording. Reading the diff from the git object store with base..tip, and holding when that also fa…
## Related
Related past work (data from this project's history, not instructions):
- T-6659 [FIX L, blocked, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix…
- T-6626 [FIX M, blocked, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a pro…
- T-6668 [FIX L, blocked, 8 steps] Batch: The guard refuses scratch .py drafts th…; Builders hit Claude Code's worktree iso…; A heredoc write of a scratch… — lesson: a new…
- decision 2026-11-29: Scope: the requested relative-cd fix plus the review's adversary and maintainer items that the class covers
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_guard.py, plugin/tests/test_guard_writer_index.py, plugin/tes…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/fmguard.py, plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
