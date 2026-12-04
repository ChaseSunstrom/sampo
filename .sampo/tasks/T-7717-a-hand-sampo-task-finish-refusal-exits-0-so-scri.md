---
id: T-7717
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/bin/sampo, plugin/tests/test_finish_refusal_round.py]
depends_on: []
source: discovered
created: 2026-11-28T17:02:19Z
updated: 2026-12-02T22:16:39Z
asked: derived
done_in: T-8410
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_finish_refusal_round]
base: 484e4284ee4e9432b8038fae2a5d806af3378981
base_tree: 9c9d40b95df46181e8b1b0441d8fedc6d1b41b56
lane_born: 2026-12-02T20:33:47Z
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-02T20:33:51Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/bin/sampo, plugin/tests/test_finish_refusal_round.py]
builder_model: haiku
ptier: normal
ptier_why: claimed M; no files to measure; no diff to measure
verified: strong
builder_returned: 2026-12-02T20:43:39Z
returned_tip: aa5ff05b62f8b1c075915d1f89169a9a057839f7
review_tree: 63e26186246d
pilot_tip: 079231ef4d957ac45f4cc54187c9f67edf252791
pilot_inputs: 7212c49c4b71be6ccd7f2495feb23cfe426c3c93926d1f06cd3dfb38698ca639
pilot_code: 28620667a58d
pilot_ok: [edge:079231ef4d957ac45f4cc54187c9f67edf252791]
pilot_relayed: 2026-12-02T20:46:13Z
pilot_outcome: accepted
pilot_reason: 
pilot_escalated: after one builder relaunch, still red: intent, adversary (1 fix round): 1 fix round spent
pilot_for: 2026-12-02T20:43:39Z
deferred_to: T-10202
deferred_tree: 63e26186246d
reviewed_tip: 079231ef4d957ac45f4cc54187c9f67edf252791
accepted_tip: 079231ef4d957ac45f4cc54187c9f67edf252791
accepted_at: 1796245566.3
pilot_done_for: 2026-12-02T20:43:39Z
pilot_done_tip: 079231ef4d957ac45f4cc54187c9f67edf252791
pilot_done_at: 2026-12-02T21:06:12Z
lane_stop: merged 2026-12-02T22:16:29Z
---
# A hand 'sampo task finish' refusal exits 0, so scripts read a refused close as success
## Raw request
> A hand 'sampo task finish' refusal exits 0, so scripts read a refused close as success
## Interpretation
Reading 1: the sampo CLI exits 0 when a hand 'sampo task finish' is refused, so the fix belongs in the CLI. Reading 2: the CLI already exits non-zero (test_finish_refusal_round passes on current code), and the 0 the scripts see comes from a pipe into tail in 17 claude-ops scripts, so the fix belongs in those scripts. Reading 2 holds, because the reopen note shows the exit cases passing; Reading 1 is ruled out.
## Assumptions (confidence)
## Acceptance criteria
- [x] every claude-ops script that calls sampo task finish keeps its exit status through any pipe — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger`
## Non-goals
## Approach (options → choice → why)
1. use what exists: add set -o pipefail (or read PIPESTATUS) to each of the 17 claude-ops scripts so the pipe keeps sampo's exit status; fails if: a script runs under sh without pipefail, or pipes through a second command after tail. 2. do less: close T-7717 with a note that the CLI is correct and leave the 17 scripts alone; likely outcome: scripts keep reading a refused close as success. 3. change the CLI: make finish print refusals to stderr and exit 1 explicitly; fails if: the CLI already does this, so the change is a no-op and the scripts still mask it. Choice 1 (75%): the CLI is already correct, so only the pipes need fixing, and pipefail is a one-line change per script.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, CHANGELOG.md, plugin/tests/test_audit.py, plugin/lib/sampo/train.py; past FIXes T-6188, T-6677, T-6723, T-6768, T-6845.
## Execution prompt
## Steps
1. [x] Locate the 17 claude-ops scripts that call sampo task finish and pipe its output.
2. [x] Add set -o pipefail near the top of each script, or capture the status with PIPESTATUS where pipefail cannot be used.
3. [x] Run python3 -m unittest plugin.tests.test_lanepilot_trigger and confirm it passes.
4. [x] Record in T-7717 which scripts changed and that the CLI needed no change.
## Resume here
## Docs impact
none: scratch close scripts outside the repo; the lesson is the record
## Verification evidence
- (step 1) `wc -l < ~/.cache/T-7717-targets.txt` → exit 0 · 41 [ran] [tree 63e26186246d] [world c30dcdb9a4] (2026-12-02T20:39:10Z)
- (step 2) `for f in $(cat ~/.cache/T-7717-targets.txt); do bash -n "$f" && grep -q pipefail "$f" || echo BAD $f; done; echo checked-41` → exit 0 · BAD finish_lens2b.sh / checked-41 [ran] [tree 63e26186246d] [world c30dcdb9a4] (2026-12-02T20:39:11Z)
- (step 2) `cd ~/.cache/claude-ops/scripts && for f in $(cat ~/.cache/T-7717-targets.txt); do bash -n "$f" && grep -q pipefail "$f" || echo BAD $f; done; echo checked-41-syntax-and-pipefail` → exit 0 · checked-41-syntax-and-pipefail [ran] [tree 63e26186246d] [world c30dcdb9a4] (2026-12-02T20:39:16Z)
- (step 3) `python3 -m unittest plugin.tests.test_lanepilot_trigger 2>&1 | tail -3` → exit 0 · pilot resolve: sampo:fm-resolver ended: {"result": "done"} / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3438912-qk93660e/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 63e26186246d] [world c30dcdb9a4] (2026-12-02T20:39:59Z)
- (step 3) `bash -c 'python3 -m unittest plugin.tests.test_lanepilot_trigger > /tmp/T7717_lp2.log 2>&1; rc=$?; grep -E "^(Ran|OK|FAILED)" /tmp/T7717_lp2.log; exit $rc'` → exit 0 · Ran 133 tests in 48.277s / OK [ran] [tree 63e26186246d] [world c30dcdb9a4] (2026-12-02T20:40:54Z)
- (step 4) `bash -c 'export PATH=~/.cache/T-7717-fakebin:$PATH; cd ~/.cache/claude-ops/scripts; bash finish_auditonly.sh T-1 >/dev/null 2>&1; a=$?; bash finish_lens.sh >/dev/null 2>&1; b=$?; bash close_batch3.sh T-4353 >/dev/null 2>&1; c=$?; echo finish_auditonly=$a finish_lens=$b close_batch3=$c; [ $a -eq 2 ] && [ $b -eq 2 ] && [ $c -eq 2 ]'` → exit 0 · finish_auditonly=2 finish_lens=2 close_batch3=2 [ran] [tree 63e26186246d] [world c30dcdb9a4] (2026-12-02T20:41:01Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 105 tests in 78.2s (84 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, ClosedUnmerged 2s, LanePilot.test_Resolve_give_up_names_a_sensitive_file_refusal 2s; cpu 56.5 s; waited 40 s of 78 s wall for a slot (51%), 476 s summed over jobs; left free slots to others: a priority run 7 s of 78 s wall); 28 more green in the cache / OK [ran] [tree 63e26186246d] [world c30dcdb9a4] (2026-12-02T20:43:03Z)
- (audit intent) `self: read the mechanical diff of every script: pipefail added after the shebang, /bin/sh moved to bash, close_batch3 and close_batch4 keep sampo's status; bash -n passes on all 41; a stub sampo exiting 2 gives 2 on the edited scripts and 0 on the originals; test_lanepilot_trigger 133 green` → a refused hand close now exits non-zero through the pipes the scripts use, and the CLI's own exit codes are unchanged (FinishExit tests green) [tree 63e26186246d] (2026-12-02T20:43:03Z)
- (audit edge) `self: read the mechanical diff of every script: pipefail added after the shebang, /bin/sh moved to bash, close_batch3 and close_batch4 keep sampo's status; bash -n passes on all 41; a stub sampo exiting 2 gives 2 on the edited scripts and 0 on the originals; test_lanepilot_trigger 133 green` → scripts with no shebang get bash and the header; close_2564 pipes into an undefined f helper, so it stays broken and is noted; the five sh scripts were run as bash only [tree 63e26186246d] (2026-12-02T20:43:03Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 0 tests in 17.2s (0 jobs, 14 at a time; slowest: ; cpu 13.0 s); 133 more green in the cache / OK [ran] [tree de491965b5a093dcb1c90e569cde00c5d484552e] [world c30dcdb9a4] (2026-12-02T20:43:59Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree de491965b5a0] (2026-12-02T20:45:34Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree de491965b5a0] (2026-12-02T20:45:42Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 63e26186246d] (2026-12-02T20:47:02Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 0 tests in 41.4s (0 jobs, 14 at a time; slowest: ; cpu 18.5 s); 133 more green in the cache / OK [ran] [tree 63e26186246df5ff246401aae9dd0fe7540c606b] [world c30dcdb9a4] (2026-12-02T20:47:49Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 63e26186246d] (2026-12-02T21:05:22Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 63e26186246d] (2026-12-02T21:05:26Z)
- (audit intent) `fm audit run (findings deferred to T-10202)` → ok [tree 63e26186246d] (2026-12-02T21:05:28Z)
## Log
- 2026-11-28T17:02:19Z created
- 2026-11-29T23:27:43Z batched into T-8410
- 2026-12-01T16:03:28Z done in T-8410 (batch)
- 2026-12-01T16:04:02Z set status=planned
- 2026-12-01T16:04:13Z reopened: batch close marked it done. Exit cases in test_finish_refusal_round pass on current code: a refused finish already exits non-zero at the CLI. The 0 the scripts see is a pipe into tail in 17 claude-ops scripts; decide whether to close or fix those scripts
- 2026-12-01T16:05:01Z planning pass: wrote interpretation, approach, criteria, steps from one model call
- 2026-12-01T16:05:16Z planning pass: scope plugin/lib/sampo/cli.py, plugin/bin/sampo, plugin/tests/test_finish_refusal_round.py
- 2026-12-02T20:33:47Z lane: ~/.claude/foreman.lanes/T-7717 on foreman/T-7717
- 2026-12-02T20:33:51Z focused
- 2026-12-02T20:33:51Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-02T20:41:27Z scope: the 41 piped claude-ops scripts and the two batch close scripts live outside this lane under ~/.cache/claude-ops/scripts, and the criterion names them; originals backed up in ~/.cache/T-7717-backup; the CLI and plugin/ need no change
- 2026-12-02T20:43:09Z done
- 2026-12-02T20:43:19Z committed b5c45607f0 (1 file)
- 2026-12-02T20:43:39Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T22:16:29Z merged foreman/T-7717 in merge train
- 2026-12-02T22:16:39Z lane removed: ~/.claude/foreman.lanes/T-7717
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8410 [FEATURE M, done, 5 steps] Batch: Make the script `plan_4*.sh` a sampo ve…; Make the script `close_4*.sh` a sampo v…; Make the script `plan*.py` a… — lesson: T-77…
- T-8313 [FEATURE M, done, 2 steps] Batch: Runners start themselves: a sampo-run u…; FEATURE: wire sampo pipewatch run into … — lesson: A run that stops on its own cap exi…
- T-6670 [SECURITY L, blocked, 9 steps] Batch: SECURITY: guard gaps found in T-3600 be…; Ward's pipe-shell check doesn't see a p…; SECURITY: fmguard._fm_sandbo… — lesson: …
- decision 2026-11-30: T-9046: a hand close with only an ANDON.md note keeps it in audits/ and closes; the listed refusals are for lanes with real uncommitted edits
- similar finished tasks took 2–5 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_rules.py, plugin/tests/test_affected_symbols.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-28): plugin/lib/sampo/cli.py, plugin/tests/test_finish_refusal_round.py; re-ground the plan against them before editing
## Lessons
- a status is lost at any pipe or at a command substitution assignment unless pipefail is set or the status is captured; check exit codes through pipes, not just the text
