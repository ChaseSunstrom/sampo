---
id: T-8614
type: FIX
tier: L
status: planned
priority: normal
scope: []
depends_on: [T-10573, T-10574, T-10575, T-10576]
source: user
created: 2026-11-30T05:46:34Z
updated: 2026-12-03T19:10:56Z
asked: verbatim
inferred_deps: [T-3111, T-3971, T-5029, T-6309, T-6707]
inferred_why: T-3111: named in its request; T-3971: named in its request; T-5029: named in its request; T-6309: named in its request; T-6707: named in its request
rival_at: 2026-12-03T19:09:52Z
rival_split: true
---
# Gates stop refusing legitimate work: read-only checks in lanes, builder-task refusals,…
## Raw request
> FIX: Gates stop refusing legitimate work: read-only checks in lanes, builder-task refusals, the surface and hook-path gates, lane bookkeeping files
>   "sampo check ambient edits" refused in lanes 382 (cli.py:7458, though editverdict.py:18 tells builders to run it); "is a builder's task" 93 (cli.py:951-956); "no builder agent on record" 39 (lanes.py:2605-2612); surface gate 124 on 29 tasks (concerns.py:1490-1512 _paths_gap); hook-path speed gate 218 on 37 tasks (lanes.py:4560-4622: whole files, no reachability from hook entry points); interpreter-code guard race about 326 (fmguard.py:7200); brief:path on ANDON.md 31 and on .fm-scratch plans 19 (_in_briefed_lane, fmguard.py:1794-1800).
>   Fix: read-only check modes allowed in lanes; the hook-path gate follows reachability from the hook entry points; lane bookkeeping (ANDON.md, .fm-scratch) exempt from brief:path; the surface gate reads the task's own diff; builder-task checks know the lane's agent.
>   Overlaps: T-3971 T-7026 T-5029 T-7833 T-6707 T-3111 T-6309 T-7045 T-6342 T-7047 T-6620.
> CONTEXT: The user asked on 2026-11-29: "Can all coand failures, agent failures, review failures, be entirely mined in detail and have batch task fixes so stuff like them stops happening, but not 1-1, just genuinely all issues." Mined: the ledger since 2026-11-22 (23,386 lens findings, 4,713 tripwire flags, every command, agent and review failure event), grouped by root cause. Each item below is one class: fix the class, not the instance, and fold the overlapping tasks it names into it.
> DONE-WHEN: each refusal shape replayed from the ledger passes, and a real violation of each gate is still refused :: python3 plugin/tests/run.py test_guard_sampo test_cli
## Interpretation
Reading 1 (chosen): seven gates refuse legitimate work in lanes, mined from the ledger; fix each refusal class so replaying its shape passes, keep a real violation refused for each. Items: (a) `sampo check ambient edits` refused in a lane (cli.py _cmd_check: the `a in (onwrite, ambient, affected) and args.words` test refuses the read-only `edits` word, though editverdict.py tells builders to run it); (b) `sampo task done/finish/audit/drop/auto` refusal 'is a builder's task' and lanes.fixes 'no builder agent on record' when the lane's agent is known another way; (c) surface gate concerns._paths_gap reads scope and attributed edits, not the task's own diff; (d) hook-path speed gate lanes.py (HOT_PATH, SPEED_HOOK, speed_gaps) judges whole files, not code reachable from a hook entry point; (e) fmguard interpreter-code guard race (a lane's own write refused mid-run); (f) fmguard _in_briefed_lane / brief:path refuses lane bookkeeping files (ANDON.md, .fm-scratch plans). Reading 2 (ruled out): loosen the guards broadly or add per-case waivers, because the request says fix the class and keep real violations refused, and the guard is a safety layer that must never be widened by pattern. Reading 3 (ruled out): only the two tracked-down trunk-red follow-ups (trunk-red check at cli.py ~1950, speed gate on a child process), which are separate log lines the task only mentions in passing.
## Assumptions (confidence)
## Acceptance criteria
- [ ] `sampo check ambient edits` and the other read-only check modes run in a lane while add, rm, paths and on/off stay refused there — verify with `python3 plugin/tests/run.py test_cli -k t8614_ambient`
- [ ] the "is a builder's task" 93 refusals and the "no builder agent on record" 39 refusals stop firing for the lane's own known agent and read-only steps, and a real builder-task close from inside a lane is still refused — verify with `python3 plugin/tests/run.py test_cli test_lanes -k t8614_builder`
- [ ] lane bookkeeping (ANDON.md, .fm-scratch plans) is exempt from brief:path in a briefed lane, a source file outside the brief and .git stay refused, and the interpreter-code guard no longer races a lane's own write — verify with `python3 plugin/tests/run.py test_guard_sampo -k t8614_guard`
- [ ] the surface gate reads the task's own diff, and the hook-path speed gate follows reachability from hook entry points; a child process on a real hook path is still refused — verify with `python3 plugin/tests/run.py test_concerns test_lanes -k t8614_gate`
- [ ] the "is a builder's task" 93 refusal stops firing for read-only steps and the lane's own agent, and closing a builder's task from inside a lane is still refused — verify with `python3 plugin/tests/run.py test_cli -k t8614_builder_task`
## Non-goals
## Approach (options → choice → why)
Option 1: one targeted change per refusal class, each with a replay test taken from the ledger shape plus a negative test that a real violation stays refused; likely outcome: seven small diffs in cli.py, lanes.py, concerns.py, fmguard.py, reviewed once, all in one lane. Option 2: use-what-exists: reuse existing exemption helpers (_in_briefed_lane, the read-only verb lists, ctx.briefed_lanes, the lane's builder meta and agent worktree name) rather than new machinery; likely outcome: smallest diff, folded into option 1. Option 3: do-less: only fix the two highest counts (ambient edits 382, hook-path gate 218); fails if the surface gate (124), builder-task (93+39), brief:path (50) and race (326) keep costing refusals every day. Option 4: rewrite the hook-path gate as a full import-reachability graph first; fails if it blows the size budget and delays the cheap fixes, so scope it to a bounded static call-graph from the hook entry points with a documented cap and a fallback to today's whole-file rule when the graph cannot be built. Choice 1+2 (80%): fix the class per item, reuse what exists, bound the reachability work.
## Risks and rollback
Risk: an exemption that is too wide lets a lane write source outside its brief, edit project config, or close a builder's task from inside the lane. Each exemption is narrow (named files, named read-only modes, the recorded agent) and has a negative test. The hook-path reachability graph could miss a real hook path: it falls back to the whole-file rule when it cannot build the graph. Rollback: revert the one lane merge; no data migrations, no state files change.
## Execution prompt
## Steps
1. [ ] Write failing tests named with t8614 for each refusal shape replayed from the ledger (ambient edits in a lane, builder-task and no-agent refusals, brief:path on ANDON.md and .fm-scratch, surface gate on a diff that touches no user-facing path, hook-path gate on a file whose hook-reachable code is unchanged) and one negative test per gate  <- CURRENT
2. [ ] cli.py _cmd_check: allow the read-only check modes (ambient edits, affected, bare listings) in a lane, keep config writes refused; replace the builder-task and lanes.fixes refusals with a lookup that uses the lane's recorded agent or worktree name
3. [ ] fmguard.py: exempt lane bookkeeping (ANDON.md, .fm-scratch) in _in_briefed_lane / brief:path and close the interpreter-code guard race for a lane's own write, keeping every other path refused
4. [ ] concerns.py _paths_gap: take the files from the task's own diff (lane branch against its base) when a lane exists, scope and attributed edits otherwise
5. [ ] lanes.py hook-path gate: restrict the check to code reachable from the hook entry points (bounded static call graph with a cap, whole-file fallback), keep the blocking verdict for a child process on a reachable path
6. [ ] Run the four criteria commands and then python3 plugin/tests/run.py test_guard_sampo test_cli test_lanes test_concerns; fix anything red
7. [ ] Self-review the diff for widened guards (each exemption narrow and tested), record decisions on the overlapping tasks (T-3971 T-7026 T-5029 T-7833 T-6707 T-3111 T-6309 T-7045 T-6342 T-7047 T-6620) and capture what is left
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T05:46:34Z created
- 2026-11-30T05:46:41Z set tier=L
- 2026-11-30T06:05:20Z data: trunk-red check refusing closes whose diff touches no red path (cli.py:1950) 791 h; speed gate on a child process (lanes.py:4618) 212 h (mine 2026-11-30)
- 2026-12-03T19:10:56Z set depends_on=['T-10573', 'T-10574', 'T-10575', 'T-10576']
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Fix all five refusal classes as classes, each with a ledger replay that now passes and a real violation that is still refused: read-only checks in lanes (`cli.py:7458`), builder-task checks (`cli.py:951-956`, `lanes.py:2605-2612`), the surface gate (`concerns.py:_paths_gap`), the hook-path speed ga…
- The same, but including the "interpreter-code guard race" (`fmguard.py:7200`, about 326 refusals). It is the largest count in the evidence, yet the "Fix:" line never mentions it. I would treat it as in scope, because the request is to fix the class, and say so explicitly.
- Fix only the five clauses on the "Fix:" line, leaving the race and the contents of the overlapping T-tasks to those tasks.
- Loosen the gates generally (downgrade to warnings or add bypass flags). This is the least likely, since DONE-WHEN requires real violations to stay refused.
Approaches:
- **Fix each predicate in place (recommended):**
- Split `ambient edits check` from its mutating siblings at `cli.py:7458`.
- Resolve the lane's recorded agent once, and use it in both `cli.py:951` and `lanes.py:2605`.
- Have `_paths_gap` read the diff from the task's base to its lane head.
Failure modes:
- **Read-only and identity exemptions leak writes:** matching on the `check` prefix lets `--fix`/`--record` forms, or a chained command, through. "Knows the lane's agent" can also let a coordinator, another lane's agent or a finished agent pass the builder-only check at `cli.py:951`, or invent a reco…
- **Gates go blind:**
- A reachability walk that misses the `fmguard.py` dispatch, subprocess calls to `bin/fm` or `bin/sampo`, or module-level import cost will pass a slow hook.
- A `_paths_gap` diff taken against moving main picks up other tasks' files. One taken only from the last commit, or without uncommitted, renamed and untracked files, misses real surface changes.
## Dissent
- [ ] rival reading: The same, but including the "interpreter-code guard race" (`fmguard.py:7200`, about 326 refusals). It is the largest count in the evidence, yet the "Fix:" line never mentions it. I would treat it as in scope, because the request is to fix the class, and say so explicitly.
- [ ] rival reading: Fix only the five clauses on the "Fix:" line, leaving the race and the contents of the overlapping T-tasks to those tasks.
- [ ] rival reading: Loosen the gates generally (downgrade to warnings or add bypass flags). This is the least likely, since DONE-WHEN requires real violations to stay refused.
- [ ] rival approach: **Fix each predicate in place (recommended):**
- [ ] rival approach: Split `ambient edits check` from its mutating siblings at `cli.py:7458`.
- [ ] rival approach: Resolve the lane's recorded agent once, and use it in both `cli.py:951` and `lanes.py:2605`.
