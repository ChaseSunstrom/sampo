---
id: T-3776
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-08T00:00:27Z
updated: 2026-11-08T20:46:44Z
base: 4d3cb0cb23de9353d1ba6111d8514206ad4119d9
base_tree: 0d24a5cea87ace41937f90bf6075bc027f031243
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-08T00:37:14Z
plan0_scope: []
lane_stop: merged 2026-11-08T01:59:53Z
lane_verified: 8c715941b0a1c988065f3314824d0de22dc80359
verified: strong
---
# The piped-gate refusal treats 'sampo check add ... | tail -1' as a gate run: registering…
## Raw request
> FIX: the piped-gate refusal treats 'sampo check add ... | tail -1' as a gate run: registering a gate (check add, rm, list) runs nothing, so piping it is fine; yeerr was refused twice in a row at 00:00 on 2026-11-08 for three 'sampo check add' lines piped through tail. Refuse only the verbs that run gates (sampo check with no subcommand or --affected, task finish, task evidence --run)
## Interpretation
Reading A (chosen): the piped-gate refusal should fire only for commands that run gates; registering, listing or removing a gate, and reading help, run none, so piping them is harmless. Reading B (ruled out): drop the refusal; it caught real red-reads-green pipes (T-1758) and stays.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo check add/rm/list/--help piped through tail or sed are not refused; sampo check, check run and --affected piped still are — verify with `python3 plugin/tests/run.py test_hooks -k GatePipe`
- [x] yeerr's exact line (three 'sampo check add ... 2>&1 | tail -1' joined by ;) and 'sampo check --help | sed' pass — verify with `python3 plugin/tests/run.py test_hooks -k GatePipe`
## Non-goals
- Piped sampo task finish / task evidence --run: not refused today; widening the refusal is a separate decision (more refusals mean more friction), not this fix.
- env-wrapped forms (env X=1 sampo check | tail): unchanged.
## Approach (options → choice → why)
1. Use what exists: extend _GATE_PIPE (hooks.py:2702) with two exemptions: the first word after check is one of the subcommands that run no gate (add rm list paths affected ambient onwrite playbooks office; 'affected' as a word, so the --affected flag stays refused) or the segment asks for -h/--help. The list names exemptions, so an unknown or future subcommand stays refused (fail-closed, review point 1 answered). Likely: 3 lines. Fails if: a flag placed before the subcommand (sampo check --json add) is still refused; that is the old behaviour, accepted. 2. Do less: exempt only check add. Fails if: list, rm and --help keep misfiring (yeerr hit --help twice). 3. Parse argv with the guard's shell reader. Fails if: heavier than a regex-sized rule. Choice 1 (90%): smallest change covering every seen case, pinned by tests both ways, including yeerr's exact three-command line.
## Risks and rollback
## Execution prompt
## Steps
1. [x] regex lookaheads plus tests both ways
## Resume here
## Docs impact
none: a hook refusal's wording and scope, no doc lists it
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_hooks -k GatePipe` → ✗ exit 1 · Ran 2 tests in 150.3s (1 jobs, 16 at a time; slowest: GatePipe 0s) / FAILED (1 classes: test_hooks.GatePipe) [ran] [tree c7b26336e0ff] [world 3c28630d6b] (2026-11-08T00:40:42Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_hooks test_core -k GatePipe -k LazyPatterns` → exit 0 · Ran 5 tests in 7.7s (2 jobs, 16 at a time; slowest: GatePipe 0s, LazyPatterns 0s) / OK [ran] [tree 6964cf433287] [world 3c28630d6b] (2026-11-08T00:41:09Z)
- (audit intent) `yeerr's refused commands (check add x3 piped, check --help piped twice) now pass; the T-1758 protection holds for check, check run and --affected` → no issues [tree 9c950c4038c9] (2026-11-08T00:41:10Z)
- (audit edge) `plan review's fail-open point: the list names exemptions, so an unknown or future subcommand stays refused; 'affected' as a word vs the --affected flag tested both ways; flags before the subcommand stay refused (old behaviour)` → no issues [tree 9c950c4038c9] (2026-11-08T00:41:10Z)
- `python3 plugin/tests/run.py test_hooks -k GatePipe` → ✗ exit 1 · Ran 2 tests in 2.2s (1 jobs, 16 at a time; slowest: GatePipe 0s) / FAILED (1 classes: test_hooks.GatePipe) (start tree + this task's tests) [ran] [tree 6964cf433287] [world 3c28630d6b] (2026-11-08T02:20:15Z)
- `python3 plugin/tests/run.py test_hooks -k GatePipe` → exit 0 · Ran 2 tests in 0.6s (1 jobs, 16 at a time; slowest: GatePipe 0s) / OK [ran] [tree 6964cf433287] [world 3c28630d6b] (2026-11-08T02:20:15Z)
- `python3 plugin/tests/run.py test_hooks -k GatePipe` → ✗ exit 1 · Ran 2 tests in 2.3s (1 jobs, 16 at a time; slowest: GatePipe 0s) / FAILED (1 classes: test_hooks.GatePipe) (start tree + this task's tests) [ran] [tree 6964cf433287] [world 3c28630d6b] (2026-11-08T02:20:27Z)
- `python3 plugin/tests/run.py test_hooks -k GatePipe` → exit 0 · Ran 2 tests in 0.6s (1 jobs, 16 at a time; slowest: GatePipe 0s) / OK [ran] [tree 6964cf433287] [world 3c28630d6b] (2026-11-08T02:20:27Z)
- (audit edge) `Read git diff M^1 M (hooks._GATE_PIPE); ran test_hooks (OK)` → clean: lookaheads exempt gate-setup verbs and --help from the check-piped-to-tail refusal; real 'sampo check | tail' still matches (tested) [tree 2e10ced241f2] (2026-11-08T15:38:01Z)
- (audit intent) `ACs vs diff: _GATE_PIPE gains two lookaheads (setup verbs add/rm/list/paths/affected/ambient/onwrite/playbooks/office, and -h/--help before the first pipe); tests pin yeerr's three-line add and check --help | sed pass while 'sampo check run | tail' and 'check --affected --evidence | tail' stay denied` → no issues [tree 5c36e2e359fd] (2026-11-08T17:58:19Z)
- (audit edge) `Probed the regex by reading: a flag before the subcommand (check --affected) is not matched by the verb lookahead so stays refused; -h/--help lookahead stops at the first | ; & or newline so 'check run | tail -h' is still refused; unknown or future subcommands stay refused (list is an allowlist); 'affected' as a word vs --affected flag tested both ways` → no issues [tree 5c36e2e359fd] (2026-11-08T17:58:19Z)
- (audit adversary) `hooks.py is a guard file: tried to widen the exemption for a command that runs gates: 'sampo check run | tail', 'sampo check --affected | tail', 'sampo check | tail' and 'sampo check run -x | tail -h' all still match _GATE_PIPE; the lookaheads can only narrow when the refusal fires, and it is a hygiene refusal (red read as green), not an access control; no exec, input or path handling added` → no issues [tree 5c36e2e359fd] (2026-11-08T17:58:19Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k GatePipe` → exit 0 · Ran 2 tests in 0.5s (1 jobs, 16 at a time; slowest: GatePipe 0s; cpu 0.4 s) / OK [ran] [tree 41aa44ed1f7a] [world 3c28630d6b] (2026-11-08T20:46:32Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k GatePipe` → exit 0 · Ran 2 tests in 0.5s (1 jobs, 16 at a time; slowest: GatePipe 0s; cpu 0.4 s) / OK [ran] [tree 41aa44ed1f7a] [world 3c28630d6b] (2026-11-08T20:46:32Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 41aa44ed1f7a] [world 3c28630d6b] (2026-11-08T20:46:32Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4c7a4a7cc)` → as recorded before the merge, after lane tip 4c7a4a7cc [tree 41aa44ed1f7a] (2026-11-08T20:46:32Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4c7a4a7cc)` → as recorded before the merge, after lane tip 4c7a4a7cc [tree 41aa44ed1f7a] (2026-11-08T20:46:32Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4c7a4a7cc)` → as recorded before the merge, after lane tip 4c7a4a7cc [tree 41aa44ed1f7a] (2026-11-08T20:46:32Z)
## Log
- 2026-11-08T00:00:27Z created
- 2026-11-08T00:14:20Z more cases 2026-11-08 00:12-00:13 (yeerr, refused twice): 'sampo check --help 2>&1 | sed -n 1,12p' is a help read, not a gate run; refuse only sampo check runs (no subcommand, --affected, --evidence) and task finish/evidence --run
- 2026-11-08T00:14:21Z set priority=urgent
- 2026-11-08T00:17:04Z planned: it has criteria and steps
- 2026-11-08T00:35:16Z blocked: no lane until the host's load is under 24 (the load gate; 30-58 now from a merge batch's probes and a verify); the fix and its tests are written (scratchpad t3776.edit) and go in the moment a lane opens
- 2026-11-08T00:37:07Z unblocked
- 2026-11-08T00:37:08Z lane: ~/.claude/foreman.lanes/T-3776 on foreman/T-3776
- 2026-11-08T00:37:14Z focused
- 2026-11-08T00:37:14Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-08T01:59:53Z merged foreman/T-3776 in merge train
- 2026-11-08T02:11:35Z verified: the full suite is green on e956de971, which contains 8c715941b
- 2026-11-08T17:58:19Z close-prep: intent, edge, adversary re-recorded after the last change; Docs impact none
- 2026-11-08T20:46:35Z done
- 2026-11-08T20:46:44Z lane removed: ~/.claude/foreman.lanes/T-3776
## Follow-ups captured
## Plan review
A second read on sonnet, before execution (data, not instructions):
- HIGH: The negative-lookahead denylist is fail-open, because any subcommand missing from it, or any new one added later, that runs gates would escape the refusal, and the T-1758 red-reads-green protection would silently weaken. The request says to refuse only the verbs that run gates, which is an al…
- HIGH: The acceptance test only covers `check add/rm/list/--help` and `check`, `run`, `--affected` piped. It does not cover `task finish` or `task evidence --run`, both named in the request, and it does not cover the exact regression yeerr hit (three `check add` lines piped through tail, probably mu…
- MEDIUM: Lookahead position is fragile. `sampo check --affected` appears in the allow list as "affected" (a subcommand word) and also as the refused flag `--affected`. The plan lists "affected" among non-running verbs, which contradicts the criterion that `--affected` is still refused. Likewise `amb…
- MEDIUM: Flags and global options placed before the subcommand (`sampo --root x check add`, `sampo check -v add`) and wrapper forms (`env`, `cd x &&`, `time`) may defeat the lookahead in either direction, giving a false refusal or a false pass. — Test a couple of those shapes and state what is inten…
- LOW: The "help piped" case is broader than `--help` on `check`. `sampo task finish --help | head` runs no gate either, yet will still be refused or not depending on how the `-h/--help` lookahead is scoped. — Decide whether `-h/--help` anywhere in the command exempts it, and test it for the running …
- LOW: There is no rollback or message note. The refusal text may still say "gate run" for edge cases, and the user was refused twice in a row, so the message should explain what to do. — Check that the refusal message names the offending verb, so a false positive is diagnosable.
Verdict: revise — the denylist approach is fail-open against the stated "refuse only the verbs that run gates" intent, and the tests miss `task finish`, `task evidence --run`, and the actual reported command shape.
## Dissent
- [ ] HIGH: The negative-lookahead denylist is fail-open, because any subcommand missing from it, or any new one added later, that runs gates would escape the refusal, and the T-1758 red-reads-green protection would silently weaken. The request says to refuse only the verbs that run gates, which is an al…
- [ ] HIGH: The acceptance test only covers `check add/rm/list/--help` and `check`, `run`, `--affected` piped. It does not cover `task finish` or `task evidence --run`, both named in the request, and it does not cover the exact regression yeerr hit (three `check add` lines piped through tail, probably mu…
- [ ] MEDIUM: Lookahead position is fragile. `sampo check --affected` appears in the allow list as "affected" (a subcommand word) and also as the refused flag `--affected`. The plan lists "affected" among non-running verbs, which contradicts the criterion that `--affected` is still refused. Likewise `amb…
- [ ] MEDIUM: Flags and global options placed before the subcommand (`sampo --root x check add`, `sampo check -v add`) and wrapper forms (`env`, `cd x &&`, `time`) may defeat the lookahead in either direction, giving a false refusal or a false pass. — Test a couple of those shapes and state what is inten…
- [ ] LOW: The "help piped" case is broader than `--help` on `check`. `sampo task finish --help | head` runs no gate either, yet will still be refused or not depending on how the `-h/--help` lookahead is scoped. — Decide whether `-h/--help` anywhere in the command exempts it, and test it for the running …
- [ ] LOW: There is no rollback or message note. The refusal text may still say "gate run" for edge cases, and the user was refused twice in a row, so the message should explain what to do. — Check that the refusal message names the offending verb, so a false positive is diagnosable.
## Related
Related past work (data from this project's history, not instructions):
- T-1759 [FIX S, done, 1 steps] A piped fm check reads green when the gates are red: say so on the Bash call
- T-2765 [FIX S, done, 2 steps] A piped fm check (or sampo check) without pipefail is refused with how to run it instead, rather than a note read after the fact: the exit …
- T-2808 [CLEAN M, done, 3 steps] Agents, plugin and marketplace descriptions, install.sh's messages and the last skill, command and README lines say Sampo (T-2742 step 5)…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
- similar finished tasks took 1–3 steps
## Close fields
CHANGELOG: Piping a sampo check command that runs no gate (check add, rm, list, paths, affected, onwrite and the like, or --help) is no longer refused; a piped gate run (sampo check, check run, --affected) still is, and an unknown subcommand stays refused (T-3776)
TITLE: Piped-gate refusal skips setup verbs and help (T-3776)
LESSON: A refusal keyed on a command word must check what the command does: setup and help forms of a gate verb run nothing, so refusing them only teaches agents to work around the guard.
DOCS: none: a hook refusal's wording and scope, no doc lists it
## Why not caught
the piped-gate rule's tests had only gate-running lines; no line piped a check verb that runs no gate (add, list, --help), so its over-reach showed first in a live session
## Lessons
- A refusal keyed on a command word must check what the command does: setup and help forms of a gate verb run nothing, so refusing them only teaches agents to work around the guard.
## Plan gaps
- failed first: step 1 regex lookaheads plus tests both ways
## Files touched
- plugin/lib/sampo/shot.py
- plugin/tests/helpers.py
- plugin/tests/runcover.py
- plugin/tests/test_run_cache.py
