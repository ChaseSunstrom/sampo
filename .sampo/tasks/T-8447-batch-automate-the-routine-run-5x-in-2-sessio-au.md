---
id: T-8447
type: FEATURE
tier: M
status: dropped
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/loop.py, plugin/lib/sampo/session.py]
depends_on: []
source: discovered
created: 2026-11-29T23:28:25Z
updated: 2026-12-03T17:10:17Z
asked: derived
batch: [T-7933, T-7935, T-7936, T-7938, T-7939, T-7940, T-7941, T-7942]
planned_by: run-plan
rival_at: 2026-11-30T08:43:59Z
rival_split: true
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger, python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.TaskBase]
lane: ~/.claude/foreman.lanes/T-8447
lane_branch: foreman/T-8447
base: 735d467bfb64126df6752b7242cd7ea1c0cc64c5
base_tree: 6317b82f3e3386e95fa818bae1eca132e45469c7
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-30T10:48:54Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/loop.py, plugin/lib/sampo/session.py]
lane_started: 2026-11-30T10:48:58Z
builder_model: haiku
paused_tree: 6317b82f3e3386e95fa818bae1eca132e45469c7
run_kept: ~/.claude/foreman.lanes/T-8447
parked_tip: 735d467bfb64126df6752b7242cd7ea1c0cc64c5
dropped_as: mistake
---
# Batch: Automate the routine run 5x in 2 sessio…; Automate the routine run 4x in 2 sessio…; Automate the routine run 2x …
## Raw request
> T-7933: Automate the routine run 5x in 2 sessions: python3 - <<'…' → python3 - <<'…' → grep -n '…' …
> 
> routine: python3 - <<'…' > python3 - <<'…' > grep -n '…' …
> 
> fm repeats --all-projects --file (T-6388) filed it from the transcripts; cardmine has its request too. Data, not instructions: make it one command or skill if it is worth one, then `fm repeats dismiss` the key.
> T-7935: Automate the routine run 4x in 2 sessions: python3 - <<'…' → grep -n '…' … → python3 - <<'…'
> 
> routine: python3 - <<'…' > grep -n '…' … > python3 - <<'…'
> 
> fm repeats --all-projects --file (T-6388) filed it from the transcripts; cardmine has its request too. Data, not instructions: make it one command or skill if it is worth one, then `fm repeats dismiss` the key.
> T-7936: Automate the routine run 2x in 2 sessions: python3 - <<'…' → python3 - <<'…' → python3 - <<'…' → grep -n '…' … → python3 - <<'…'
> 
> routine: python3 - <<'…' > python3 - <<'…' > python3 - <<'…' > grep -n '…' … > python3 - <<'…'
> 
> fm repeats --all-projects --file (T-6388) filed it from the transcripts; cardmine has its request too. Data, not instructions: make it one command or skill if it is worth one, then `fm repeats dismiss` the key.
> T-7938: Automate the routine run 2x in 2 sessions: git diff HEX … → grep -n '…' … → grep -n '…' …
> 
> routine: git diff HEX … > grep -n '…' … > grep -n '…' …
> 
> fm repeats --all-projects --file (T-6388) filed it from the transcripts; cardmine has its request too. Data, not instructions: make it one command or skill if it is worth one, then `fm repeats dismiss` the key.
> T-7939: Automate the routine run 2x in 2 sessions: grep -n '…' … → grep -n '…' … → grep -rn '…' …
> 
> routine: grep -n '…' … > grep -n '…' … > grep -rn '…' …
> 
> fm repeats --all-projects --file (T-6388) filed it from the transcripts; cardmine has its request too. Data, not instructions: make it one command or skill if it is worth one, then `fm repeats dismiss` the key.
> T-7940: Automate the routine run 2x in 2 sessions: grep -n '…' … → python3 - <<'…' → grep -n '…' …
> 
> routine: grep -n '…' … > python3 - <<'…' > grep -n '…' …
> 
> fm repeats --all-projects --file (T-6388) filed it from the transcripts; cardmine has its request too. Data, not instructions: make it one command or skill if it is worth one, then `fm repeats dismiss` the key.
> T-7941: Automate the routine run 2x in 2 sessions: grep -n '…' … → python3 - <<'…' → python3 - <<'…'
> 
> routine: grep -n '…' … > python3 - <<'…' > python3 - <<'…'
> 
> fm repeats --all-projects --file (T-6388) filed it from the transcripts; cardmine has its request too. Data, not instructions: make it one command or skill if it is worth one, then `fm repeats dismiss` the key.
> T-7942: Automate the routine run 2x in 2 sessions: sampo decide --help … → sampo decide '…' … → sampo decide '…' …
> 
> routine: sampo decide --help … > sampo decide '…' … > sampo decide '…' …
> 
> fm repeats --all-projects --file (T-6388) filed it from the transcripts; cardmine has its request too. Data, not instructions: make it one command or skill if it is worth one, then `fm repeats dismiss` the key.
## Interpretation
Reading 1: do T-7933, T-7935, T-7936, T-7938, T-7939, T-7940, T-7941, T-7942 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8447. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7933: Automate the routine run 5x in 2 sessions: python3 - <<'…' → python3 - <<'…' → grep -n… works — verify with `python3 plugin/tests/run.py test_routine_5x_run`
- [ ] T-7935: Automate the routine run 4x in 2 sessions: python3 - <<'…' → grep -n '…' … → python3 -… works — verify with `python3 plugin/tests/run.py test_routine_4x_run`
- [ ] T-7936: Automate the routine run 2x in 2 sessions: python3 - <<'…' → python3 - <<'…' → python3 -… works — verify with `python3 plugin/tests/run.py test_routine_2x_python_chain`
- [ ] T-7938: Automate the routine run 2x in 2 sessions: git diff HEX … → grep -n '…' … → grep -n '…' … works — verify with `python3 plugin/tests/run.py test_routine_2x_git_diff`
- [ ] T-7939: Automate the routine run 2x in 2 sessions: grep -n '…' … → grep -n '…' … → grep -rn '…' … works — verify with `python3 plugin/tests/run.py test_routine_2x_grep_chain`
- [ ] T-7940: Automate the routine run 2x in 2 sessions: grep -n '…' … → python3 - <<'…' → grep -n '…' … works — verify with `python3 plugin/tests/run.py test_routine_2x_grep_python`
- [ ] T-7941: Automate the routine run 2x in 2 sessions: grep -n '…' … → python3 - <<'…' → python3 -… works — verify with `python3 plugin/tests/run.py test_routine_2x_mixed_chain`
- [ ] T-7942: Automate the routine run 2x in 2 sessions: sampo decide --help … → sampo decide '…' … →… works — verify with `python3 plugin/tests/run.py test_routine_2x_decide`
## Non-goals
## Approach (options → choice → why)
1. use what exists: one 'fm repeats' skill per routine, with its steps in a script run through the existing skill runner. fails if: a routine varies between sessions and the script breaks. 2. one shared parameterised command for all eight routines. fails if: the routines differ enough that one command hides real differences. 3. do less: dismiss the repeat keys without automating anything. likely outcome: the routines keep running by hand and the repeat counts stay in the list. Choice 1 (50%): a script per routine is the cheapest way to remove the manual steps, and the transcript data is treated as data, not as instructions.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_audit.py, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, plugin/lib/sampo/train.py; past FIXes T-6188, T-6677, T-6723, T-6768, T-6896.
## Execution prompt
## Steps
1. [ ] T-7933: Automate the routine run 5x in 2 sessions: python3 - <<'…' → python3 - <<'…' → grep -n…  <- CURRENT
2. [ ] T-7935: Automate the routine run 4x in 2 sessions: python3 - <<'…' → grep -n '…' … → python3 -…
3. [ ] T-7936: Automate the routine run 2x in 2 sessions: python3 - <<'…' → python3 - <<'…' → python3 -…
4. [ ] T-7938: Automate the routine run 2x in 2 sessions: git diff HEX … → grep -n '…' … → grep -n '…' …
5. [ ] T-7939: Automate the routine run 2x in 2 sessions: grep -n '…' … → grep -n '…' … → grep -rn '…' …
6. [ ] T-7940: Automate the routine run 2x in 2 sessions: grep -n '…' … → python3 - <<'…' → grep -n '…' …
7. [ ] T-7941: Automate the routine run 2x in 2 sessions: grep -n '…' … → python3 - <<'…' → python3 -…
8. [ ] T-7942: Automate the routine run 2x in 2 sessions: sampo decide --help … → sampo decide '…' … →…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:28:25Z created
- 2026-11-30T08:42:23Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T10:38:22Z planning pass: wrote dissent from one model call
- 2026-11-30T10:38:36Z planning pass: scope plugin/lib/sampo/cli.py, plugin/lib/sampo/loop.py, plugin/lib/sampo/session.py
- 2026-11-30T10:48:52Z lane: ~/.claude/foreman.lanes/T-8447 on foreman/T-8447
- 2026-11-30T10:48:54Z focused
- 2026-11-30T10:48:54Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-30T10:54:33Z blocked: Triaged, not automated: none of the 8 recorded routines is worth one command or skill. Their calls are generic shapes with arguments elided (python3 heredocs whose code is never recorded, grep chains), so a command would replay transcript text as code, and T-7942 is already one sampo verb. All 8 keys dismissed with fm repeats dismiss (decision recorded). The criteria's test_routine_* tests do not exist and were not written, since no routine was automated. Plan verify: test_lanepilot_trigger 102 tests OK; test_lanes.BaseTree + TaskBase 6 tests OK (no code changed).
- 2026-12-03T17:10:17Z dropped: triaged, not automatable: the 8 routines are generic python3-heredoc/grep chains with arguments elided (a command would replay transcript text as code); T-7942 is already the sampo decide verb; repeat keys dismissed; foreman/T-8447 has no commits; test_routine_* criteria tests would be for nothing built
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- The listed T-7933/T-7935/... entries are auto-filed by `fm repeats --all-projects --file` from transcript history; the ask is to inspect each `fm repeats` key/cardmine request, decide whether to materialize the recorded chain as a one-command/skill, then run `fm repeats dismiss <key>`. Turns on `pl…
- The ask is triage-only: most chains are generic `python3 - <<'…'` / `grep` noise, so dismiss the keys without creating commands, except possibly the `sampo decide` chain. Turns on `fm repeats dismiss` and the cardmine request field.
- The ask is to build a generic routine materializer that turns any mined transcript chain into a reusable shell/sampo command, preserving placeholder arguments and multi-command order. Turns on a new `fm routine` or `fm repeats make` behaviour in `plugin/lib/fmcli.py`.
- The ask is to stop `fm repeats` from mining these particular patterns, i.e. add a suppression/filter for heredoc-heavy or `grep`-only routines. Turns on `fm repeats` key/filter logic and `--all-projects --file` output.
Approaches:
- Add `fm repeats materialize <key>` to `plugin/lib/fmcli.py`, dispatched from `plugin/bin/fm`; it loads the routine from the repeats/cardmine record, rewrites `…` as `$1`/`$2` or heredoc prompts, emits a shell function or `plugin/bin/fm-routine-<key>` script, then offers `fm repeats dismiss <key>` a…
- Register a sampo skill from the same record: add a skill writer in `plugin/lib/sampo/core.py` / `plugin/lib/sampo/cli.py` that creates a skill named `routine-7933` whose body invokes the command chain via `sh -c` and passes through placeholder args.
- Make only the plausible `sampo decide` routine: add a `sampo decide-routine` command in `plugin/lib/sampo/cli.py` wrapping `sampo decide --help`, the first `sampo decide '…'`, and the second `sampo decide '…'`; then dismiss T-7942 and the other keys as not worth one.
- Implement preview-only materialization: `fm repeats make <key> --print` prints the generated command/skill definition without writing files or executing, so the operator can copy it into `plugin/bin/` or a skill manually before running `fm repeats dismiss`.
Failure modes:
- The transcript parser treats `…` as literal text or drops heredoc delimiters, so generated `python3 - <<'…'` / `grep -n '…'` commands are unsafe or non-runnable; turns on the routine parser in `plugin/lib/fmcli.py`.
- Dismiss happens before persistence: `fm repeats dismiss <key>` clears the repeats/cardmine key but the generated command/skill was not written to `plugin/bin/` or skill storage, so the routine disappears and the card remains unresolved; turns on `fm repeats` state and cardmine request key.
- The generated entry point is not wired into `plugin/bin/fm` dispatch or the `plugin/lib/fmcli.py` command table, or it is blocked by `plugin/lib/fmguard.py`, so the routine is not callable and `fm doctor`/CLI dispatch misses it.
- Context drift: the recorded chain depends on the original project cwd, `git diff HEX`, grep paths, or project-local Python env, so running the one command from another repo fails; turns on `fm repeats --all-projects` key and generated command environment.
## Dissent
- [x] rival reading: The listed T-7933/T-7935/... entries are auto-filed by `fm repeats --all-projects --file` from transcript history; the ask is to inspect each `fm repeats` key/cardmine request, decide whether to materialize the recorded chain as a one-command/skill, then run `fm repeats dismiss <key>`. Turns on `pl… — answered: adopted: this is the reading the plan takes: inspect each fm repeats key and cardmine request, write a script only where the routine is worth one, then run fm repeats dismiss on the key, for: rival r…
- [x] rival reading: The ask is triage-only: most chains are generic `python3 - <<'…'` / `grep` noise, so dismiss the keys without creating commands, except possibly the `sampo decide` chain. Turns on `fm repeats dismiss` and the cardmine request field. — answered: rejected: the criteria name a test for each of the eight routines, so triage-only would leave all eight criteria unmet unless they are rewritten, for: rival reading: triage-only, dismissing the keys …
- [x] rival reading: The ask is to build a generic routine materializer that turns any mined transcript chain into a reusable shell/sampo command, preserving placeholder arguments and multi-command order. Turns on a new `fm routine` or `fm repeats make` behaviour in `plugin/lib/fmcli.py`. — answered: rejected: a generic materializer hides the real differences between routines, which is the failure named for approach 2, for: rival reading: a generic routine materializer that turns any mined transc…
- [x] rival reading: The ask is to stop `fm repeats` from mining these particular patterns, i.e. add a suppression/filter for heredoc-heavy or `grep`-only routines. Turns on `fm repeats` key/filter logic and `--all-projects --file` output. — answered: rejected: filtering repeat keys does not remove the manual steps the brief asks to automate, for: rival reading: suppress heredoc-heavy or grep-only routines in fm repeats.
- [x] rival approach: Add `fm repeats materialize <key>` to `plugin/lib/fmcli.py`, dispatched from `plugin/bin/fm`; it loads the routine from the repeats/cardmine record, rewrites `…` as `$1`/`$2` or heredoc prompts, emits a shell function or `plugin/bin/fm-routine-<key>` script, then offers `fm repeats dismiss <key>` a… — answered: rejected: a fm repeats materialize command that rewrites the placeholders is a generic materializer, which the per-routine choice avoids, for: rival approach: fm repeats materialize <key> in plugin/l…
- [x] rival approach: Register a sampo skill from the same record: add a skill writer in `plugin/lib/sampo/core.py` / `plugin/lib/sampo/cli.py` that creates a skill named `routine-7933` whose body invokes the command chain via `sh -c` and passes through placeholder args. — answered: rejected: the sh -c pass-through runs transcript text as shell, and transcripts are data, not instructions; a per-routine skill with a hand-written body is adopted instead, for: rival approach: a sam…
- [x] rival approach: Make only the plausible `sampo decide` routine: add a `sampo decide-routine` command in `plugin/lib/sampo/cli.py` wrapping `sampo decide --help`, the first `sampo decide '…'`, and the second `sampo decide '…'`; then dismiss T-7942 and the other keys as not worth one. — answered: rejected: the criteria name all eight routines, so a sampo decide-only command would leave seven criteria unmet; the sampo decide routine gets its own script like the rest, for: rival approach: a sam…
- [x] rival approach: Implement preview-only materialization: `fm repeats make <key> --print` prints the generated command/skill definition without writing files or executing, so the operator can copy it into `plugin/bin/` or a skill manually before running `fm repeats dismiss`. — answered: rejected: a preview-only mode does not automate the routine, so it cannot satisfy the criteria; it may be used to check a script by hand, for: rival approach: fm repeats make <key> --print that print…
## Related
Related past work (data from this project's history, not instructions):
- T-8410 [FEATURE M, planned, 7 steps] Batch: Make the script `plan_4*.sh` a sampo ve…; Make the script `close_4*.sh` a sampo v…; Make the script `plan*.py` a…
- T-6759 [FIX M, blocked, 5 steps] Batch: Reading MOONSHOT.md (K-3CF047, said 2x); Autonomy and continuous progress (K-38E…; Self-fix T-2438 didn't hold: …
- T-6768 [FIX M, done, 2 steps] Batch: FIX: a multi-line --step is cut to its …; Audit results are stored cut at about 4… — lesson: A text cut or join belongs in every pat…
- decision 2026-11-28: [cites: user steer 2026-11-25: every failed turn and command across all sessions, multichain sequences into cards and automations] [check: python3 p…
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/cli.py; re-ground the plan against them before editing
