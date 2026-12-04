---
id: T-5500
type: FIX
tier: L
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T01:04:55Z
updated: 2026-11-29T18:10:56Z
base_note: Calibration: this plan states Choice 45% where all closes (only 3 FIX L) held on the first finish 95% of the time: 50 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
done_in: T-6689
---
# Guard blocks become fixes where the fix is safe and known: the top categories of the…
## Raw request
> FIX: guard blocks become fixes where the fix is safe and known: the top categories of the last week (system 79, brief 71, core 60) each get the rewrite or the one-line start the block now asks for, done by the hook, so a block costs no turn
> CONTEXT: the user, 2026-11-21: "how can we improve it even more? so shit isn't constantly just running, like running as few as possible, also massively increasing output for tokens, reducing failures, etc. and just getting shit done quicker, because stuff still takes forever from when I request it to it being done"
> CONTEXT: the user, 2026-11-21: "also should we create a lot more types of subagents? like different kinds of reviewers, builders, etc. and why are subagents still containing "fm" in the name? like "sampo:fm-builder" instead of just "sampo:builder" and also "general-purpose"?"
> CONTEXT: measured in research/throughput-2026-11-21.md (T-5488): user tasks take 9.8 h median and 284 h at p90 from request to done; a builder runs 40 min but work takes 2 to 5 h of hand-offs; 317 of 324 queued tasks are marked source user, derived ones included; builders 80 turns and 3.4M cache-read tokens a run; 362 general-purpose agents in 4 days ran on the session's Opus model; 56% of module edits rerun every importer's tests; 237 guard blocks in 7 days.
## Interpretation
Reading 1 (chosen): the first slice rewrites by hook the two commonest block reasons, and leaves the rest as blocks. From the ledger's guard_block events in the last 7 days (state/projects/foreman-4a056f/ledger.jsonl), brief blocks are mostly 'written from interpreter code' (a path the script writes), 'a file the script writes at a computed path' and 'not known before it runs' ($S/x.txt; fmguard.py:5476-5485, 7707); system blocks are '$X in a sampo command is filled in by the shell' and 'this text becomes a command sampo runs and holds $X' (fmguard.py:8601-8607). Reading 2 (ruled out): rewriting core-category blocks (interpreter code imports sampo), because a core block is a safety rule and a rewrite there widens what an agent can do.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A Bash command whose only block is a $VAR it can resolve is rewritten with the literal value and allowed by the hook, and one with an unresolvable $VAR is still blocked — verify with `python3 plugin/tests/run.py test_guard_fix -k rewrite_known_var`
- [ ] Every fixed block still logs a guard_block event with fixed=true so the counts stay honest — verify with `python3 plugin/tests/run.py test_guard_fix -k fixed_block_logged`
## Non-goals
## Approach (options → choice → why)
1) use what exists: in _pre_tool_use after block is set (hooks.py:3177-3196), when block.rule is one of an allowlist, return permissionDecision allow with updatedInput. For system rules, expand the shell variable that the same command assigned earlier and is known (e.g. $S set to the scratchpad) into the literal value, which is exactly what the message tells the agent to do (fmguard.py:8601 'write the value into the command'). Likely outcome: removes a retry turn for those cases. Fails if: updatedInput from a PreToolUse hook is not honoured on the installed Claude Code, or the rewritten text changes meaning.
2) do less: leave the command alone and make the block message carry the exact rewritten command, so the retry is one paste. Likely outcome: still costs a turn, but the retry always works.
3) Fix the cause: have the builder contract and brief say to use literal paths; the 71 brief blocks come from computed $S paths. Fails if: agents keep generating them.
4) Allow the rules outright. Fails if: it breaks the ward.
Choice 1 for the top two rules only, with option 2 as the fallback for the rest (45%): this is the only option that actually removes the turn, but it depends on updatedInput working, so a probe goes first.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first: write test_guard_fix.py with rewrite_known_var and fixed_block_logged, using the guard try helper from test_guard_try.py.  <- CURRENT
2. [ ] Probe: confirm the installed Claude Code honours updatedInput from PreToolUse (a doctor check). If it does not, drop to option 2.
3. [ ] Add a fix_for(block, pl) function in hooks.py, an allowlist keyed by Block.rule (fmguard.py:212), called after _guard_decision.
4. [ ] Replay the last week's blocks through it (sampo replay) and report how many are fixed, with the matching ledger count.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T01:04:55Z created
- 2026-11-22T01:17:59Z set tier=L
- 2026-11-22T01:18:07Z planned: it has criteria and steps
- 2026-11-22T01:18:11Z plan: files it changes: plugin/lib/sampo/hooks.py, plugin/lib/fmguard.py, plugin/tests/test_guard_fix.py
- 2026-11-26T01:50:27Z batched into T-6689
- 2026-11-29T18:10:56Z done in T-6689 (batch)
## Follow-ups captured
