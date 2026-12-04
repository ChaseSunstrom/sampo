---
id: T-6626
type: FIX
tier: M
status: planned
priority: urgent
scope: [plugin/cards/_lib/cardkit.py, plugin/lib/sampo/callcards.py, plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_plan.py, plugin/lib/sampo/plan.py, plugin/lib/sampo/brief.py, plugin/cards/py-outline/card.json, plugin/tests/test_callcards.py, plugin/tests/test_doctor.py, plugin/lib/sampo/doctor.py, ANDON.md, plugin/tests/test_zz_probe.py, CHANGELOG.md, plugin/lib/sampo/cli.py]
depends_on: []
source: user
created: 2026-11-26T01:49:45Z
updated: 2026-12-03T06:07:12Z
asked: derived
batch: [T-3207, T-4280, T-4401, T-4444, T-5528, T-5658, T-5665, T-5674]
builder_model: haiku
review_freed: 2026-11-26T04:12:18Z
lane_branch: foreman/T-6626
base: d8006f0406fece000482924568bfef170da87d56
base_tree: 5938b44c8b4c12a06945c9e640035eb1a129ccd4
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-26T04:32:43Z
plan0_scope: [plugin/cards/_lib/cardkit.py, plugin/lib/sampo/callcards.py]
resume_why: the lane pilot gave up resolving its park; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: # ANDON: T-6168 fix round 1: one edit blocked by a lease (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: tip moved during review (lane was at 7423edcc0684, now 7423edcc0684); nothing accepted, rerun the pilot
review_tree: 7510d8d1ed96
changes_asked: lane-pilot
changes_asked_at: 2026-11-27T21:40:51Z
changes_asked_tree: a83fcca9cfe9
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py
verified: strong
unproven: [meaning]
pilot_tip: 06fe247c161bdc31602392c4a10ba03963f4fdc2
pilot_code: 7965867329f5
pilot_ok: [edge:755d54b504a127e6965a8c9cac820b71ae689a63, operator:755d54b504a127e6965a8c9cac820b71ae689a63]
pilot_reason: tip moved during review (lane was at 7423edcc0684, now 7423edcc0684); nothing accepted, rerun the pilot
builder_returned: 2026-11-27T19:55:44Z
returned_tip: 248ed9b11598dd5d744d6b171a26b70a28097e7c
pilot_for: 2026-11-27T19:55:44Z
pilot_done_at: 2026-11-27T21:51:35Z
pilot_exc_tip: ff9d37efca4abfb32991bff257cba33f95d60c2e
pilot_exc_tries: 1
pilot_started: 1795814118
resolves: [changes_asked@2026-11-27T21:15:19Z, changes_asked@2026-11-27T21:18:19Z]
resolve_causes: [no-commit, no-commit]
resolve_reported: cap
pilot_outcome: exception
pilot_done_for: 2026-11-27T19:55:44Z
pilot_done_tip: ff9d37efca4abfb32991bff257cba33f95d60c2e
parked_tip: 1796fb5134d72d9f559db94cc31eff40e7f0b36d
parked_for: T-9495
builder: 2026-12-03T06:07:12Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-…
## Raw request
> T-3207: guard over-refusal: a fed python heredoc that only reads plugin/lib/X.py after a cd chain is refused as a core write, because the coarse rule treats every quoted path as a write target
> T-4280: The edit guard reads a comparison inside a quoted awk or python program as a redirect into a file (awk '$1 > 1700', a shell-quoted y>1, a python heredoc that only reads): four refusals of read-only commands in one hour (2026-11-11), each costing a rewrite into a script file
> T-4401: FIX: the guard calls a read-only python loop over state/ a direct state write (state-direct:written-from-interpreter-code, 3 in the 2026-11-11 digest): when it cannot prove a write it takes every quoted path as a write target, and its proof allows only builtin open and four imports. Read the script's AST for what it does: paths opened only for reading (open's default mode, Path.read_text, glob, os.path) with no write call anywhere are proved reads; a twin that writes stays refused. Loosens a guard: the self-change gate decides
> T-4444: FIX: the builder-brief plan gate names one missing piece of the Approach section per refusal (options count, then outcomes, then a use-what-exists option, then a do-less option): four round trips for one section. It should list every gap of the section in one refusal.
> T-5528: FIX: sampo lane brief's planned-enough refusal names one miss per call, so a plan takes several round trips: T-5518 on 2026-11-21 was refused for no do-less option, then no use-what-exists option, then option 2 without a failure mode (3 extra calls on one brief). The refusal lists every miss at once, and sampo task plan --file (T-5516) runs the same readiness check per task as it writes, reporting each task's misses before any brief
> T-5658: FIX: `sampo card call` read output is a compact text form: py-outline of macros.py prints 800 bytes or less (3,869 now) @plugin/lib/sampo/callcards.py @plugin/cards/_lib/cardkit.py
> CONTEXT: (extra block from C48 and C54 grounding, saving 4) `sampo card call py-outline path=plugin/lib/sampo/macros.py` printed 3,869 bytes in 137 lines for an 8,488-byte file, where `sampo outline` prints 367 bytes in 12 lines and compact JSON of the same facts is still 2,918 bytes; callcards.py:1937 pretty-prints facts with json.dumps(indent=2), so a card in the lead session costs ten times its native verb. Tier hint: S.
> DONE-WHEN: the default output of a read card is one line per item (a card may declare how) and --json keeps the full facts :: test "$(sampo card call py-outline path=plugin/lib/sampo/macros.py | wc -c)" -le 800
> DONE-WHEN: a test pins the text form and its --json equivalence :: python3 plugin/tests/run.py test_callcards -k cli_facts_compact
> T-5665: FIX: `sampo card call` runs each card write through the same per-file guard fm code uses, so a card cannot write a file an Edit would be refused @plugin/lib/sampo/callcards.py
> CONTEXT: (C59, saving 3) cmd_card calls call(...) with no guard (callcards.py:1931) although call() takes guard= and _guarded refuses what the guard refuses (callcards.py:1270, :1338), and fm code passes Smith.card_guard on every write (smith.py:4147); the PreToolUse hook sees only the Bash text, never what the card writes, so credentials, state-direct, brief and self-change rules do not apply to a card's writes from the lead session. Scope pinning exists (callcards.py:775). Tier hint: M.
> DONE-WHEN: a write card aimed at a credential path or a state-folder file is refused with `refused:` and writes nothing :: python3 plugin/tests/run.py test_callcards -k cli_call_guards_writes
> DONE-WHEN: a write card inside scope on an open task still applies :: python3 plugin/tests/run.py test_callcards -k cli_call_allows_scoped_write
> T-5674: FIX: Card requests are redacted before they are filed: pick() writes the task text unredacted to requests.jsonl @plugin/lib/sampo/callcards.py
> CONTEXT: (C57, saving 1) callcards.py:1746 appends {"text": str(text)[:2000]} through core.append_line (core.py:3312, no redaction) on every pick miss; 35 of the 92 rows in state/callcards/requests.jsonl carry raw task text, so a token pasted into a task lands in state; calls.jsonl keeps no inputs (callcards.py:1211). The jail itself is built (callcards.py:613, :68, test_callcards.py:44-400); missing: a live self-test (doctor.py:3384 asks only landlock.available()). Tier hint: S.
> DONE-WHEN: a task containing a token-shaped string is filed redacted :: python3 plugin/tests/run.py test_callcards -k pick_miss_redacted
> DONE-WHEN: doctor runs a jail self-test row: a jailed child fails to read ~/.ssh, open a socket and write outside scratch :: python3 plugin/tests/run.py test_doctor -k card_jail_self_test
## Interpretation
Reading 1: do T-3207, T-4280, T-4401, T-4444, T-5528, T-5658, T-5665, T-5674 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6626. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3207: Guard over-refusal: a fed python heredoc that only reads plugin/lib/X.py after a cd… works — verify with `python3 plugin/tests/run.py test_guard -k cd_heredoc_read_passes`
- [x] T-4280: The edit guard reads a comparison inside a quoted awk or python program as a redirect… works — verify with `python3 plugin/tests/run.py test_guard -k quoted_comparison_is_no_redirect`
- [x] T-4401: FIX: the guard calls a read-only python loop over state/ a direct state write… works — verify with `python3 plugin/tests/run.py test_guard -k read_only_loop_over_state_passes`
- [x] T-4444: FIX: the builder-brief plan gate names one missing piece of the Approach section per… works — verify with `python3 plugin/tests/run.py test_plan -k names_every_approach_gap`
- [x] T-5528: Sampo lane brief's planned-enough refusal names one miss per call, so a plan takes… works — verify with `python3 plugin/tests/run.py test_plan -k every_miss_at_once`
- [x] T-5658: the default output of a read card is one line per item (a card may declare how) and --json keeps the full facts — verify with `test "$(sampo card call py-outline path=plugin/lib/sampo/macros.py | wc -c)" -le 800`
- [x] T-5658: a test pins the text form and its --json equivalence — verify with `python3 plugin/tests/run.py test_callcards -k cli_facts_compact`
- [x] T-5665: a write card aimed at a credential path or a state-folder file is refused with `refused:` and writes nothing — verify with `python3 plugin/tests/run.py test_callcards -k cli_call_guards_writes`
- [x] T-5665: a write card inside scope on an open task still applies — verify with `python3 plugin/tests/run.py test_callcards -k cli_call_allows_scoped_write`
- [x] T-5674: a task containing a token-shaped string is filed redacted — verify with `python3 plugin/tests/run.py test_callcards -k pick_miss_redacted`
- [x] T-5674: doctor runs a jail self-test row: a jailed child fails to read ~/.ssh, open a socket and write outside scratch — verify with `python3 plugin/tests/run.py test_doctor -k card_jail_self_test`
## Non-goals
## Approach (options → choice → why)
1) One lane for the whole batch, in step order: guard (T-3207, T-4280, T-4401), plan gate (T-4444, T-5528), cards (T-5658, T-5665, T-5674). Every member's failing tests are written first; each step runs only its own tests; one gate run, one review and one commit at close. Likely outcome: one review and one gate run for overlapping files. fails if: the T-4401 AST read proof passes a write the coarse rule refused (a credential or state-direct write), so the refusal tests for every write path are pinned before the loosening. 2) Eight tasks, one lane each. Likely outcome: eight lane starts and eight gate runs over callcards.py and the guard module, with merge conflicts on shared files and more cost than the batch. 3) Three lanes by file cluster: guard, plan gate, cards. fails if: T-5665 and T-5674 both edit callcards.py around cmd_card and pick() at once, so the merges conflict and the second lane rebases over the first. 4) use what exists: reuse _guarded (plugin/lib/sampo/callcards.py:1572) and the Smith.card_guard that fm code passes on every write (smith.py:4147) for T-5665. Likely outcome: cmd_card refuses what an Edit refuses, with no new guard code; for T-5674 reuse the existing redaction helper if core has one, else add a single one. 5) do less: ship T-5658, T-5665 and T-5674 (callcards.py and cardkit.py only) now, and capture T-3207, T-4280, T-4401, T-4444 and T-5528 as follow-up tasks. Likely outcome: three fixed items land in one lane and five wait for their own plan, since loosening the guard and the plan gate changes refusal behaviour in every lane. Choice 1 (82%): the batch is one request (the brief's Reading 1), so one lane shares the test setup and one gate run; the main risk in option 1, a loosened guard, is caught by refusal tests written first, and option 3 would only split the file overlap it cannot avoid. Option 5 is the fallback if the guard tests cannot be written in this lane.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_callcards.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/cardauthor.py, docs/map/files-lib-4.md, plugin/tests/test_cardauthor.py.
## Execution prompt
## Steps
1. [x] T-3207: Guard over-refusal: a fed python heredoc that only reads plugin/lib/X.py after a cd…
2. [x] T-4280: The edit guard reads a comparison inside a quoted awk or python program as a redirect…
3. [x] T-4401: FIX: the guard calls a read-only python loop over state/ a direct state write…
4. [x] T-4444: FIX: the builder-brief plan gate names one missing piece of the Approach section per…
5. [x] T-5528: Sampo lane brief's planned-enough refusal names one miss per call, so a plan takes…
6. [x] T-5658: `sampo card call` read output is a compact text form: py-outline of macros.py prints 800…
7. [x] T-5665: `sampo card call` runs each card write through the same per-file guard fm code uses, so…
8. [x] T-5674: Card requests are redacted before they are filed: pick() writes the task text unredacted…
## Resume here
<!-- auto -->
- 2026-11-27T19:49:30Z steps 8/8 done
- git: foreman/T-6626; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_doctor.py, CHANGELOG.md
- failures met: wc: test_plan.py: no such file or directory
## Docs impact
CHANGELOG.md: T-6626 entries (guard reads, pathlib/os refusals, card text form, card_guard refusal, card rank redaction, doctor jail self-test); line ~261 corrected for card call --json
## Verification evidence
- (ac 3) `timeout 600 python3 plugin/tests/run.py test_guard -k read_only_loop_over_state_passes 2>&1 | grep -v "^$" | tail -12` → ✗ exit 1 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: InterpreterReads 0s; cpu 1.3 s) / FAILED (1 classes: test_guard.InterpreterReads) [ran] [tree 3ff425dbae18] [world c30dcdb9a4] (2026-11-27T07:10:43Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k cd_heredoc_read_passes` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: InterpreterReads 0s; cpu 1.2 s) / OK [ran] [tree 741124c04a55] [world c30dcdb9a4] (2026-11-27T07:13:44Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k quoted_comparison_is_no_redirect` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: InterpreterReads 0s; cpu 1.2 s) / OK [ran] [tree 741124c04a55] [world c30dcdb9a4] (2026-11-27T07:13:46Z)
- (step 3) `python3 plugin/tests/run.py test_guard -k read_only_loop_over_state_passes` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: InterpreterReads 0s; cpu 1.2 s) / OK [ran] [tree 741124c04a55] [world c30dcdb9a4] (2026-11-27T07:13:49Z)
- (step 4) `python3 plugin/tests/run.py test_plan -k names_every_approach_gap` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: PlanGateMisses 0s; cpu 1.4 s) / OK [ran] [tree 741124c04a55] [world c30dcdb9a4] (2026-11-27T07:13:52Z)
- (step 5) `python3 plugin/tests/run.py test_plan -k every_miss_at_once` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: PlanGateMisses 0s; cpu 1.3 s) / OK [ran] [tree 741124c04a55] [world c30dcdb9a4] (2026-11-27T07:13:54Z)
- (step 6) `test "$(sampo card call py-outline path=plugin/lib/sampo/macros.py | wc -c)" -le 800` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6626 [ran] [tree 741124c04a55] [world c30dcdb9a4] (2026-11-27T07:13:55Z)
- (step 7) `python3 plugin/tests/run.py test_callcards -k cli_facts_compact` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: CompactCli 1s; cpu 1.5 s) / OK [ran] [tree 741124c04a55] [world c30dcdb9a4] (2026-11-27T07:13:58Z)
- (ac 8) `python3 plugin/tests/run.py test_callcards -k cli_call_guards_writes 2>&1 | tail -25` → ✗ exit 1 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: Cli 0s; cpu 1.3 s) / FAILED (1 classes: test_callcards.Cli) [ran] [tree 15a3ca638777] [world c30dcdb9a4] (2026-11-27T07:21:30Z)
- (ac 8) `python3 plugin/tests/run.py test_callcards -k cli_call_guards_writes 2>&1 | grep -B2 -A6 "Error"` → ✗ exit 1 · Ran 1 test in 0.653s / FAILED (failures=1) [ran] [tree aa141cad2bb2] [world c30dcdb9a4] (2026-11-27T07:21:50Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k cd_heredoc_read_passes` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: InterpreterReads 0s; cpu 1.2 s) / OK [ran] [tree b0d64a128dac] [world c30dcdb9a4] (2026-11-27T07:24:00Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k quoted_comparison_is_no_redirect` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: InterpreterReads 0s; cpu 1.2 s) / OK [ran] [tree b0d64a128dac] [world c30dcdb9a4] (2026-11-27T07:24:02Z)
- (step 3) `python3 plugin/tests/run.py test_guard -k read_only_loop_over_state_passes` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: InterpreterReads 0s; cpu 1.2 s) / OK [ran] [tree b0d64a128dac] [world c30dcdb9a4] (2026-11-27T07:24:04Z)
- (step 4) `python3 plugin/tests/run.py test_plan -k names_every_approach_gap` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: PlanGateMisses 0s; cpu 1.4 s) / OK [ran] [tree b0d64a128dac] [world c30dcdb9a4] (2026-11-27T07:24:07Z)
- (step 5) `python3 plugin/tests/run.py test_plan -k every_miss_at_once` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: PlanGateMisses 0s; cpu 1.3 s) / OK [ran] [tree b0d64a128dac] [world c30dcdb9a4] (2026-11-27T07:24:09Z)
- (step 6) `test "$(sampo card call py-outline path=plugin/lib/sampo/macros.py | wc -c)" -le 800` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6626 [ran] [tree b0d64a128dac] [world c30dcdb9a4] (2026-11-27T07:24:10Z)
- (step 7) `python3 plugin/tests/run.py test_callcards -k cli_facts_compact` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: CompactCli 1s; cpu 1.5 s) / OK [ran] [tree b0d64a128dac] [world c30dcdb9a4] (2026-11-27T07:24:13Z)
- (step 8) `python3 plugin/tests/run.py test_callcards -k pick_miss_redacted` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: Calls 0s; cpu 1.2 s) / OK [ran] [tree b0d64a128dac] [world c30dcdb9a4] (2026-11-27T07:24:15Z)
- (step 8) `python3 plugin/tests/run.py test_doctor -k card_jail_self_test` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: Checks 0s; cpu 1.2 s) / OK [ran] [tree b0d64a128dac] [world c30dcdb9a4] (2026-11-27T07:24:19Z)
- (step 7) `python3 plugin/tests/run.py test_callcards -k cli_call_guards_writes` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: Cli 1s; cpu 1.7 s) / OK [ran] [tree b0d64a128dac] [world c30dcdb9a4] (2026-11-27T07:24:24Z)
- (step 7) `python3 plugin/tests/run.py test_callcards -k cli_call_allows_scoped_write` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 16 at a time; slowest: Cli 2s; cpu 2.5 s) / OK [ran] [tree b0d64a128dac] [world c30dcdb9a4] (2026-11-27T07:24:28Z)
- (step 3) `python3 plugin/tests/run.py test_guard -k read_only_loop_over_state_passes` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: InterpreterReads 0s; cpu 1.2 s) / OK [ran] [tree 6e3650aa7a2e] [world c30dcdb9a4] (2026-11-27T07:29:35Z)
- (audit intent) `fix matches the T-4401 contract` → os.path proves only as the base of a reading function; alias regression test covers remove, unlink, rename via q.os [tree 6e3650aa7a2e] (2026-11-27T07:33:12Z)
- (audit adversary) `q=os.path; q.os.remove bypass` → refused now: any .os attribute refused, os.path must be followed by a reading attribute; os.path.exists still passes [tree 6e3650aa7a2e] (2026-11-27T07:33:12Z)
- `python3 plugin/tests/run.py test_guard -k os_path_alias_is_no_read_only_proof` → exit 0 · Ran 1 tests in 6.2s (1 jobs, 16 at a time; slowest: InterpreterReads 0s; cpu 5.9 s) / OK (start tree + this task's tests) [ran] [tree 6e3650aa7a2e] [world c30dcdb9a4] (2026-11-27T07:33:44Z)
- `python3 plugin/tests/run.py test_guard -k os_path_alias_is_no_read_only_proof` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: InterpreterReads 0s; cpu 1.2 s) / OK [ran] [tree 6e3650aa7a2e] [world c30dcdb9a4] (2026-11-27T07:33:44Z)
- (step 3) `python3 plugin/tests/run.py test_guard -k os_path_alias_is_no_read_only_proof` → ✗ exit 1 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: InterpreterReads 0s; cpu 1.4 s) / FAILED (1 classes: test_guard.InterpreterReads) [ran] [tree 979c840f5043] [world c30dcdb9a4] (2026-11-27T07:33:56Z)
- (step 3) `python3 plugin/tests/run.py test_guard -k os_path_alias_is_no_read_only_proof` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: InterpreterReads 0s; cpu 1.4 s) / OK [ran] [tree 6e3650aa7a2e] [world c30dcdb9a4] (2026-11-27T07:34:04Z)
- `python3 plugin/tests/run.py test_guard -k os_path_alias_is_no_read_only_proof` → exit 0 · Ran 1 tests in 6.3s (1 jobs, 16 at a time; slowest: InterpreterReads 0s; cpu 5.9 s) / OK (start tree + this task's tests) [ran] [tree 6e3650aa7a2e] [world c30dcdb9a4] (2026-11-27T07:34:16Z)
- `python3 plugin/tests/run.py test_guard -k os_path_alias_is_no_read_only_proof` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: InterpreterReads 0s; cpu 1.2 s) / OK [ran] [tree 6e3650aa7a2e] [world c30dcdb9a4] (2026-11-27T07:34:16Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k cd_heredoc_read_passes` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: InterpreterReads 0s; cpu 1.0 s) / OK [ran] [tree 6e3650aa7a2e] [world c30dcdb9a4] (2026-11-27T07:34:57Z)
- (ac 2) `python3 plugin/tests/run.py test_guard -k quoted_comparison_is_no_redirect` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: InterpreterReads 0s; cpu 1.1 s) / OK [ran] [tree 6e3650aa7a2e] [world c30dcdb9a4] (2026-11-27T07:34:57Z)
- (ac 3) `python3 plugin/tests/run.py test_guard -k read_only_loop_over_state_passes` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T07:29:35Z [ran] [tree 6e3650aa7a2e] [world c30dcdb9a4] (2026-11-27T07:34:57Z)
- (ac 4) `python3 plugin/tests/run.py test_plan -k names_every_approach_gap` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: PlanGateMisses 0s; cpu 1.1 s) / OK [ran] [tree 6e3650aa7a2e] [world c30dcdb9a4] (2026-11-27T07:34:57Z)
- (ac 5) `python3 plugin/tests/run.py test_plan -k every_miss_at_once` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: PlanGateMisses 0s; cpu 1.1 s) / OK [ran] [tree 6e3650aa7a2e] [world c30dcdb9a4] (2026-11-27T07:34:57Z)
- (ac 6) `test "$(sampo card call py-outline path=plugin/lib/sampo/macros.py | wc -c)" -le 800` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6626 [ran] [tree 6e3650aa7a2e] [world c30dcdb9a4] (2026-11-27T07:34:57Z)
- (ac 7) `python3 plugin/tests/run.py test_callcards -k cli_facts_compact` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: CompactCli 0s; cpu 1.3 s) / OK [ran] [tree 6e3650aa7a2e] [world c30dcdb9a4] (2026-11-27T07:34:57Z)
- (ac 8) `python3 plugin/tests/run.py test_callcards -k cli_call_guards_writes` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: Cli 1s; cpu 1.8 s) / OK [ran] [tree 6e3650aa7a2e] [world c30dcdb9a4] (2026-11-27T07:34:57Z)
- (ac 9) `python3 plugin/tests/run.py test_callcards -k cli_call_allows_scoped_write` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: Cli 1s; cpu 2.1 s) / OK [ran] [tree 6e3650aa7a2e] [world c30dcdb9a4] (2026-11-27T07:34:57Z)
- (ac 10) `python3 plugin/tests/run.py test_callcards -k pick_miss_redacted` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: Calls 0s; cpu 1.0 s) / OK [ran] [tree 6e3650aa7a2e] [world c30dcdb9a4] (2026-11-27T07:34:57Z)
- (ac 11) `python3 plugin/tests/run.py test_doctor -k card_jail_self_test` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: Checks 0s; cpu 0.9 s) / OK [ran] [tree 6e3650aa7a2e] [world c30dcdb9a4] (2026-11-27T07:34:57Z)
- (audit edge) `reviewer pass (one fm-reviewer): HIGH alias bypass q=os.path; q.os.remove. Fixed test-first: red evidence on the reverted tree, green after. Full run test_guard test_plan test_callcards test_doctor: 1193 tests, only the 4 pre-existing LaneAutoFocus fails (red on HEAD)` → os.path alias, q.os and os.path.sys refused; os.path.exists still reads [tree 6e3650aa7a2e] (2026-11-27T07:34:57Z)
- (audit maintainer) `reviewer pass (one fm-reviewer): HIGH alias bypass q=os.path; q.os.remove. Fixed test-first: red evidence on the reverted tree, green after. Full run test_guard test_plan test_callcards test_doctor: 1193 tests, only the 4 pre-existing LaneAutoFocus fails (red on HEAD)` → _open_targets rule is structural (base of a reading attribute), not a name check [tree 6e3650aa7a2e] (2026-11-27T07:34:57Z)
- (audit edge) `reviewer pass (one fm-reviewer): HIGH alias bypass q=os.path; q.os.remove. Fixed test-first: red evidence on the reverted tree, green after. Runs: test_guard test_plan test_callcards test_doctor 1193 tests; all test_guard* + test_fast_equiv test_safety test_hooks test_cli test_lanes 1694 tests: only failures are LaneAutoFocus x4 (red on HEAD) and test_lanes SpeedStanding (red with HEAD fmguard too, captured T-7227)` → os.path alias, q.os and os.path.sys refused; os.path.exists still reads [tree 6e3650aa7a2e] (2026-11-27T07:40:28Z)
- (audit maintainer) `reviewer pass (one fm-reviewer): HIGH alias bypass q=os.path; q.os.remove. Fixed test-first: red evidence on the reverted tree, green after. Runs: test_guard test_plan test_callcards test_doctor 1193 tests; all test_guard* + test_fast_equiv test_safety test_hooks test_cli test_lanes 1694 tests: only failures are LaneAutoFocus x4 (red on HEAD) and test_lanes SpeedStanding (red with HEAD fmguard too, captured T-7227)` → _open_targets rule is structural (base of a reading attribute), not a name check [tree 6e3650aa7a2e] (2026-11-27T07:40:28Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k cd_heredoc_read_passes` → exit 0 · Ran 1 tests in 2.9s (1 jobs, 8 at a time; slowest: InterpreterReads 0s; cpu 1.3 s) / OK [ran] [tree 69cfc063f8b2] [world c30dcdb9a4] (2026-11-27T19:44:30Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k quoted_comparison_is_no_redirect` → exit 0 · Ran 1 tests in 3.1s (1 jobs, 8 at a time; slowest: InterpreterReads 0s; cpu 1.3 s) / OK [ran] [tree 69cfc063f8b2] [world c30dcdb9a4] (2026-11-27T19:44:35Z)
- (step 3) `python3 plugin/tests/run.py test_guard -k read_only_loop_over_state_passes` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 8 at a time; slowest: InterpreterReads 0s; cpu 1.3 s) / OK [ran] [tree 69cfc063f8b2] [world c30dcdb9a4] (2026-11-27T19:44:40Z)
- (step 4) `python3 plugin/tests/run.py test_plan -k names_every_approach_gap` → exit 0 · Ran 1 tests in 3.8s (1 jobs, 8 at a time; slowest: PlanGateMisses 1s; cpu 1.5 s) / OK [ran] [tree 69cfc063f8b2] [world c30dcdb9a4] (2026-11-27T19:44:47Z)
- (step 5) `python3 plugin/tests/run.py test_plan -k every_miss_at_once` → exit 0 · Ran 1 tests in 3.5s (1 jobs, 8 at a time; slowest: PlanGateMisses 1s; cpu 1.4 s) / OK [ran] [tree 69cfc063f8b2] [world c30dcdb9a4] (2026-11-27T19:44:53Z)
- (step 6) `python3 plugin/tests/run.py test_callcards -k cli_facts_compact` → exit 0 · Ran 1 tests in 4.5s (1 jobs, 8 at a time; slowest: CompactCli 1s; cpu 1.6 s) / OK [ran] [tree 69cfc063f8b2] [world c30dcdb9a4] (2026-11-27T19:45:01Z)
- (step 7) `python3 plugin/tests/run.py test_callcards -k cli_call_guards_writes` → exit 0 · Ran 1 tests in 4.8s (1 jobs, 8 at a time; slowest: Cli 2s; cpu 1.9 s) / OK [ran] [tree 69cfc063f8b2] [world c30dcdb9a4] (2026-11-27T19:45:09Z)
- (step 8) `python3 plugin/tests/run.py test_doctor -k card_jail_self_test` → exit 0 · Ran 1 tests in 3.6s (1 jobs, 8 at a time; slowest: Checks 0s; cpu 1.3 s) / OK [ran] [tree 69cfc063f8b2] [world c30dcdb9a4] (2026-11-27T19:45:15Z)
- `python3 plugin/tests/run.py test_guard -k dynamic_lookups_reach_no_module` → ✗ exit 1 · Ran 1 tests in 13.8s (1 jobs, 8 at a time; slowest: InterpreterReads 0s; cpu 6.2 s) / FAILED (1 classes: test_guard.InterpreterReads) (start tree + this task's tests) [ran] [tree 69cfc063f8b2] [world c30dcdb9a4] (2026-11-27T19:45:39Z)
- `python3 plugin/tests/run.py test_guard -k dynamic_lookups_reach_no_module` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 8 at a time; slowest: InterpreterReads 0s; cpu 1.3 s) / OK [ran] [tree 69cfc063f8b2] [world c30dcdb9a4] (2026-11-27T19:45:39Z)
- (audit intent) `reviewer pass (one fm-reviewer): intent read on 65fb60944 and 248ed9b11` → MEDIUM: changelog overclaimed from-import refusal → narrowed; MEDIUM doctor no-Landlock assertion → fixed; ANDON.md restored; pre-existing briefed computed from-import gap → T-7452 [tree 464cba2e1289] (2026-11-27T19:49:28Z)
- (audit adversary) `reviewer pass (one fm-reviewer): adversary read on 65fb60944 and 248ed9b11` → pre-existing gaps only: briefed computed from-import writer → T-7452; unconfined os.symlink/makedirs/chmod → T-7453; destructive sinks fail closed [tree 464cba2e1289] (2026-11-27T19:49:29Z)
- (audit intent) `one fm-reviewer pass per lens on 65fb60944 and 248ed9b11; the two MEDIUM findings fixed in 248ed9b11, pre-existing gaps captured (T-7452, T-7453)` → changes needed (changelog overclaim narrowed, ANDON restored, no-Landlock assertion fixed); clean after fix [tree 464cba2e1289] (2026-11-27T19:50:45Z)
- (audit adversary) `one fm-reviewer pass per lens on 65fb60944 and 248ed9b11; the two MEDIUM findings fixed in 248ed9b11, pre-existing gaps captured (T-7452, T-7453)` → pre-existing gaps only, captured T-7452 (briefed computed from-import), T-7453 (unconfined os.symlink/makedirs/chmod); destructive sinks fail closed [tree 464cba2e1289] (2026-11-27T19:50:45Z)
- (audit edge) `one fm-reviewer pass per lens on 65fb60944 and 248ed9b11; the two MEDIUM findings fixed in 248ed9b11, pre-existing gaps captured (T-7452, T-7453)` → no-Landlock row asserted 'not available' against a 'not checked' detail, fixed; list/number facts and numeric format specs covered by test [tree 464cba2e1289] (2026-11-27T19:50:45Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 464cba2e1289] (2026-11-27T20:02:23Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 464cba2e1289] (2026-11-27T20:02:24Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ebbfdf470e97] (2026-11-27T20:08:17Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree ebbfdf470e97] (2026-11-27T20:08:18Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6508885be326] (2026-11-27T21:49:12Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 6508885be326] (2026-11-27T21:49:13Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6508885be326] (2026-11-27T21:51:33Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 6508885be326] (2026-11-27T21:51:33Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7510d8d1ed96] (2026-11-27T22:09:27Z)
## Log
- 2026-11-26T01:49:45Z created
- 2026-11-26T02:41:48Z lane: ~/.claude/foreman.lanes/T-6626 on foreman/T-6626
- 2026-11-26T02:42:37Z lane removed: ~/.claude/foreman.lanes/T-6626
- 2026-11-26T02:42:40Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-26T04:12:22Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-11-26T04:30:04Z lane: ~/.claude/foreman.lanes/T-6626 on foreman/T-6626
- 2026-11-26T04:32:29Z criterion 1 verify: `` → `python3 plugin/tests/run.py test_guard -k cd_heredoc_read_passes`
- 2026-11-26T04:32:32Z criterion 2 verify: `` → `python3 plugin/tests/run.py test_guard -k quoted_comparison_is_no_redirect`
- 2026-11-26T04:32:33Z criterion 3 verify: `` → `python3 plugin/tests/run.py test_guard -k read_only_loop_over_state_passes`
- 2026-11-26T04:32:34Z criterion 4 verify: `` → `python3 plugin/tests/run.py test_plan -k names_every_approach_gap`
- 2026-11-26T04:32:36Z criterion 5 verify: `` → `python3 plugin/tests/run.py test_plan -k every_miss_at_once`
- 2026-11-26T04:32:43Z focused
- 2026-11-26T04:32:43Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-26T04:32:51Z focused
- 2026-11-27T07:11:22Z set scope=['plugin/cards/_lib/cardkit.py', 'plugin/lib/sampo/callcards.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_plan.py', 'plugin/lib/sampo/plan.py', 'plugin/lib/sampo/brief.py']
- 2026-11-27T07:11:22Z scope widened: fmguard.py and test_guard.py hold the guard batch (T-3207, T-4280, T-4401); plan gate per T-4444/T-5528 (names of plan and brief files to confirm)
- 2026-11-27T07:12:33Z set scope=['plugin/cards/_lib/cardkit.py', 'plugin/lib/sampo/callcards.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_plan.py', 'plugin/lib/sampo/plan.py', 'plugin/lib/sampo/brief.py', 'plugin/cards/py-outline/card.json', 'plugin/tests/test_callcards.py', 'plugin/tests/test_doctor.py']
- 2026-11-27T07:12:33Z scope widened for T-5658 (py-outline card.json text shape) and the card tests
- 2026-11-27T07:17:49Z hypothesis: card_guard refuses a write to .claude/settings.json (guard judges the write; input check refuses .env as credential). Testing cli_call_guards_writes / allows_scoped / pick_miss_redacted; rules out: the state-folder absolute path (input check says not relative inside worktree)
- 2026-11-27T07:23:44Z scope widened: plugin/lib/sampo/doctor.py and plugin/tests/test_doctor.py for T-5674 criterion 11 (the jail self-test row the brief asks for)
- 2026-11-27T07:23:46Z set scope=['plugin/cards/_lib/cardkit.py', 'plugin/lib/sampo/callcards.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_plan.py', 'plugin/lib/sampo/plan.py', 'plugin/lib/sampo/brief.py', 'plugin/cards/py-outline/card.json', 'plugin/tests/test_callcards.py', 'plugin/tests/test_doctor.py', 'plugin/lib/sampo/doctor.py']
- 2026-11-27T07:29:33Z scope: ANDON.md removed: answered, moved aside (T-6168's andon in a reused lane)
- 2026-11-27T07:33:33Z follow-ups settled: f-62bebc87 captured T-7225
- 2026-11-27T07:33:34Z scope: ANDON.md deleted (answered, moved aside; T-6168's andon in a reused lane); plugin/tests/test_zz_probe.py was a transient probe, now gone
- 2026-11-27T07:34:36Z scope: ANDON.md deleted: T-6168's andon, answered and moved aside in a reused lane; test_zz_probe.py was a transient probe and is gone
- 2026-11-27T07:34:37Z set scope=['plugin/cards/_lib/cardkit.py', 'plugin/lib/sampo/callcards.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_plan.py', 'plugin/lib/sampo/plan.py', 'plugin/lib/sampo/brief.py', 'plugin/cards/py-outline/card.json', 'plugin/tests/test_callcards.py', 'plugin/tests/test_doctor.py', 'plugin/lib/sampo/doctor.py', 'ANDON.md', 'plugin/tests/test_zz_probe.py']
- 2026-11-27T07:40:41Z affected tests waived: worker lane cannot run the full gate (sampo check is refused here); the affected set is 245 files; the guard-related modules were run by hand (1694 tests, failures listed in the audit), and the full g
- 2026-11-27T07:40:45Z done
- 2026-11-27T07:40:51Z committed 483b5fb83 (10 files)
- 2026-11-27T08:08:17Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T19:37:53Z set scope=['plugin/cards/_lib/cardkit.py', 'plugin/lib/sampo/callcards.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_plan.py', 'plugin/lib/sampo/plan.py', 'plugin/lib/sampo/brief.py', 'plugin/cards/py-outline/card.json', 'plugin/tests/test_callcards.py', 'plugin/tests/test_doctor.py', 'plugin/lib/sampo/doctor.py', 'ANDON.md', 'plugin/tests/test_zz_probe.py', 'CHANGELOG.md']
- 2026-11-27T19:37:56Z scope: CHANGELOG.md added: the batch's user-visible entries (pilot operator and maintainer findings on the changelog)
- 2026-11-27T19:38:35Z set scope=['plugin/cards/_lib/cardkit.py', 'plugin/lib/sampo/callcards.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_plan.py', 'plugin/lib/sampo/plan.py', 'plugin/lib/sampo/brief.py', 'plugin/cards/py-outline/card.json', 'plugin/tests/test_callcards.py', 'plugin/tests/test_doctor.py', 'plugin/lib/sampo/doctor.py', 'ANDON.md', 'plugin/tests/test_zz_probe.py', 'CHANGELOG.md', 'plugin/lib/sampo/cli.py']
- 2026-11-27T19:39:06Z scope: cli.py added: _guard_ctx takes the call's root so card_guard reuses it (pilot maintainer finding, callcards 1572 rebuilt the context and dropped scratch and confine)
- 2026-11-27T19:49:00Z follow-ups settled: f-883ab8af captured T-7452, f-5cd0acd6 captured T-7453
- 2026-11-27T19:51:10Z done
- 2026-11-27T19:55:44Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T20:43:25Z lane pilot: reviewed at db76a3293fb6, changes needed: waiting for the builder's next commit
- 2026-11-27T21:18:35Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: no-commit, no-commit): the lane waits for a person
- 2026-11-27T21:51:35Z lane pilot: tip moved during review (lane was at 755d54b504a1, now 06fe247c161b); nothing accepted, rerun the pilot
- 2026-11-27T22:47:48Z blocked: the lane pilot gave up resolving its park; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: # ANDON: T-6168 fix round 1: one edit blocked by a lease (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: tip moved during review (lane was at 7423edcc0684, now 7423edcc (resumed 2 times by the queue runner: no more resumes)
- 2026-12-03T06:03:25Z lane removed: ~/.claude/foreman.lanes/T-6626 (branch foreman/T-6626 kept: not merged)
- 2026-12-03T06:04:12Z unblocked
- 2026-12-03T06:07:12Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6626.builder.md
- 2026-12-03T06:07:12Z builder brief past the 8000-char cap (9977 chars), briefed anyway: the kept branch carries most of the work; the builder finishes it
## Follow-ups captured
- [captured T-7225] FIX: T-6626's lane wrote ~/.cache/claude-ops/t3207_repro.py outside its worktree though T-6166 (done) confines interpreter writes in a lane: find the write path T-6166 misses and close it (f-62bebc87 folded)
- [captured T-7452] FEATURE: Guard: a briefed session's from-import writer (from os import remove) aimed at a computed path is judged only by scope; the level-2 refusal applies only with no task focused (found by the T-6626 audit, pre-existing design) (f-883ab8af folded)
- [captured T-7453] FEATURE: Guard: with no Landlock or confinement, unconfined sessions skip _CONFINED_WRITE_API, so os.symlink, os.makedirs and os.chmod into the state folder pass (fmguard.py:7184-7186; pre-existing, found by the T-6626 audit) (f-5cd0acd6 folded)
- [ ] FEATURE: test_guard: 7 failures at HEAD on foreman/T-6626 — LaneAutoFocus x4, NativeBuild.test_an_installer_file_on_a_line_that_runs_code_is_an_installer_start (2 subtests), PluginChanges.test_evasions_are_caught (getattr(fmcore,'ASK_TTL')) (f-021d8f62 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6812 [PERFORMANCE M, planned, 8 steps] Batch: Self-healing refusals: when the guard o…; `sampo card list` and `--json` stop pri…; `sampo card call` prints a r…
- T-6149 [FEATURE M, active, 3 steps] Native output compression: delta reruns, JSON and log shrinkers, fetch saved output by part (Headroom's features remade)
- T-6814 [FEATURE L, planned, 8 steps] Batch: `sampo card why-not "<task>" NAME` expl…; `sampo codemod rename` is symbol-aware …; A "wrap" card is a manifest …
- decision 2026-11-22: T-5547 round 6 converges on two variable classes: a Sampo-specific state variable set in assignment shape anywhere in the command text (quotes, bodi…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_callcards.py
## Why not caught
test_guard -k dynamic_lookups_reach_no_module and -k pathlib_parser_reaches_no_module; test_callcards -k text_form_survives; test_doctor -k jail
## Lessons
- a proof that checks an attribute's name alone misses any alias: check what the attribute is reached through
## Files touched
- plugin/tests/test_guard.py
- plugin/lib/fmguard.py
- plugin/tests/test_plan.py
- plugin/lib/sampo/callcards.py
- plugin/cards/py-outline/card.json
- plugin/tests/test_callcards.py
- plugin/tests/test_zz_probe.py
- plugin/tests/test_doctor.py
- plugin/lib/sampo/doctor.py
- CHANGELOG.md
- ANDON.md
- plugin/lib/sampo/cli.py
## Measurements
none: _reach_level runs one ast.parse per interpreter unit per Bash call; the cli.py change is a root argument only; unmeasured
