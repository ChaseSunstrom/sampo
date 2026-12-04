---
id: T-3506
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-06T19:06:01Z
updated: 2026-11-22T01:42:22Z
base: a929a82e53dd7d70c8b7aa807c8df48117f3f8e0
base_tree: 595525860cea1fe974e97d130b9dc6a72712151a
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-06T19:08:56Z
plan0_scope: []
lane_stop: merged 2026-11-18T17:20:07Z
lane_verified: 57484d9166b8bb7ba1696b699dd0ca35ac54718c
verified: strong
---
# setup links ~/.local/bin/sampo beside fm, doctor checks it, and install rewrites an outdated Foreman block in ~/.claude/CLAUDE.md
## Raw request
> setup links ~/.local/bin/sampo beside fm, doctor checks it, and install rewrites an outdated Foreman block in ~/.claude/CLAUDE.md
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] setup links sampo and fm, sampo doctor names a missing sampo link, and install-user replaces a CLAUDE.md block that differs from the current one (the old '# Foreman' block included) — verify with `python3 plugin/tests/run.py test_setup`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] link sampo, doctor check and block rewrite, test-first
## Resume here
## Docs impact
none: the CLAUDE.md block text is unchanged, only when it is refreshed
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_setup test_doctor` → exit 0 · Ran 168 tests in 16.8s (54 jobs, 16 at a time; slowest: ViewsRepair 6s, LockProbe 3s, Command 3s) / OK [ran] [tree 3b4b667c0972] [world 2f1906870a] (2026-11-06T19:11:57Z)
- (audit self) `read the rework report and setup.py's plan_install and _read changes; trunk's T-4841 link and doctor check kept` → only the span from the begin marker to its end marker is replaced; a current block is a no-op; an unclosed marker is left; CRLF and the bytes after the end marker kept (newline=''); test_setup and shape modules OK [tree 21b52b2073ae] (2026-11-18T06:50:30Z)
- (audit adversary) `a user's own CLAUDE.md text around the block, a marker typed by the user, a missing end marker` → nothing outside the marker span is touched, byte for byte across four tail variants; an unclosed begin marker changes nothing; tests use a temp HOME only [tree 21b52b2073ae] (2026-11-18T06:50:30Z)
- `python3 plugin/tests/run.py test_setup -k block` → ✗ exit 1 · Ran 2 tests in 8.1s (1 jobs, 4 at a time; slowest: Install 1s; cpu 4.9 s) / FAILED (1 classes: test_setup.Install) (start tree + this task's tests) [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T18:10:37Z)
- `python3 plugin/tests/run.py test_setup -k block` → exit 0 · Ran 2 tests in 5.3s (1 jobs, 4 at a time; slowest: Install 1s; cpu 1.6 s) / OK [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T18:10:37Z)
- (ac 1) `python3 plugin/tests/run.py test_setup` → exit 0 · Ran 71 tests in 239.5s (10 jobs, 16 at a time; slowest: Install 8s, NoClaude 6s, InstallScript 4s; cpu 26.5 s; waited 222 s of 240 s wall for a slot (93%), 1012 s summed over jobs); 10 more green in the cache / OK [ran] [tree 6e2173107a2c] [world c30dcdb9a4] (2026-11-22T01:41:38Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 6e2173107a2c] [world c30dcdb9a4] (2026-11-22T01:41:38Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2230731c5)` → as recorded before the merge, after lane tip 2230731c5 [tree 6e2173107a2c] (2026-11-22T01:41:38Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2230731c5)` → as recorded before the merge, after lane tip 2230731c5 [tree 6e2173107a2c] (2026-11-22T01:41:38Z)
## Log
- 2026-11-06T19:06:01Z created
- 2026-11-06T19:06:18Z lane: ~/.claude/foreman.lanes/T-3506 on foreman/T-3506
- 2026-11-06T19:08:56Z focused
- 2026-11-06T19:08:56Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-06T19:11:00Z focused
- 2026-11-08T06:09:32Z land: parked: conflicts with foreman/build: plugin/lib/sampo/doctor.py
- 2026-11-18T03:23:42Z lane triage 2026-11-17: REWORK on today's trunk: Three parts: link ~/.local/bin/sampo, doctor check, rewrite an outdated Sampo block in the user CLAUDE.md. / Link + doctor are on trunk as T-4841: setup.py:54 sampo_link, :249 _new_links, doctor.py:1275 check_sampo_link. / Block rewrite is NOT on trunk: setup.py:223 still if md is None or BEGIN not in md (never refreshes an existing block); live user file still says 'Foreman is installed'.
- 2026-11-18T06:50:17Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-18T17:20:07Z merged foreman/T-3506 in merge train
- 2026-11-18T17:46:26Z verified: the full suite is green on 63e4ad8b3, which contains 57484d916
- 2026-11-18T18:18:25Z land: close refused: T-3506 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-3506 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3506 --run "<test cmd>", both times), or say why there is none (sampo task set T-3506 --section "Regression test" --text "none: <why>"); its lane … @ 0e70c807ce26 2230731c5 ad5ea1920248
- 2026-11-18T18:27:43Z land --merged: left active: T-3506 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-3506 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3506 --run "<test cmd>", both times), or say w…
- 2026-11-19T06:39:59Z land --merged: left active: the trunk's gates are red, so no close rides on them: the full sampo check is already running on this tree (pid 489976, started 2026-11-19T06:31:58Z); its output is in /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/check5339.out: wait for it rather than…
- 2026-11-19T12:31:05Z land: close refused: T-3506 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-3506 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3506 --run "<test cmd>", both times), or say why there is none (sampo task set T-3506 --section "Regression test" --text "none: <why>"); its lane … @ 0e70c807ce26 2230731c5 23d9d1270dda
- 2026-11-19T14:37:38Z land --merged: left active: T-3506 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-3506 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3506 --run "<test cmd>", both times), or say w…
- 2026-11-19T16:38:15Z land: close refused: T-3506 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-3506 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3506 --run "<test cmd>", both times), or say why there is none (sampo task set T-3506 --section "Regression test" --text "none: <why>"); its lane … @ 0e70c807ce26 2230731c5 74b9c0b6ba61
- 2026-11-19T17:41:03Z land --merged: left active: T-3506 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-3506 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3506 --run "<test cmd>", both times), or say w…
- 2026-11-20T19:57:16Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✓ fm doctor → exit 0 · WARN core integrity protected core differs from the last commit: plugin/lib/sampo/louhi.py, plugin/lib/sampo/models.py — commit it through a task, or git checkout it back / fm doctor: OK (67 pass, 19 warn, 0 fail) (32.7 s)…
- 2026-11-20T20:18:56Z land: close refused: T-3506 not finished, nothing ran: 1 thing missing; T-3506: the newest full sampo check on this tree failed (python3 plugin/tests/run.py: test_run.EnvClassified.test_every_env_name_sampo_reads_is_an_operator_switch_or_a_named_harness_name): fix it and run sampo check again before closing; its lane is kept @ 4f33f573f7ee 2230731c5 4b96c957ba4d
- 2026-11-22T00:36:59Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T01:41:46Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T01:41:54Z done
- 2026-11-22T01:42:11Z committed 5ee678dcb (2 files)
- 2026-11-22T01:42:22Z lane removed: ~/.claude/foreman.lanes/T-3506
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-1324 [FIX S, done, 2 steps] fm doctor notices a missing or wrong ~/.local/bin/fm link and says the fix — lesson: Every install step that matters outside Claude Code (a…
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- research readme-site-audit: Seven read-only auditors, one per slice; each claim checked against code and live data. Findings below are verified
- decision 2026-10-15: Update Claude Code with its native installer (claude install latest → ~/.local/bin, which updates itself without root) and put ~/.local/bin first on…
- similar finished tasks took 2–9 steps
## Close fields
CHANGELOG: install-user now rewrites an outdated Sampo block in the user CLAUDE.md to the current text, the old '# Foreman' block included, and leaves every other byte of the file alone (T-3506).
TITLE: install-user refreshes an outdated Sampo block in CLAUDE.md (T-3506)
LESSON: A file the installer edits must be read without newline translation, or a "touch only our block" rewrite silently changes line endings elsewhere.
NUMBERS: none: behaviour fix, no measured metric
DOCS: none: the CLAUDE.md block text is unchanged, only when it is refreshed
## Measurements
none: behaviour fix, no measured metric
## Lessons
- A file the installer edits must be read without newline translation, or a "touch only our block" rewrite silently changes line endings elsewhere.
