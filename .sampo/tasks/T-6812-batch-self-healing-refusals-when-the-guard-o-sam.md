---
id: T-6812
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: [plugin/cards/py-callers, plugin/lib/sampo/callcards.py]
depends_on: [T-5593, T-5610]
source: user
created: 2026-11-26T01:51:31Z
updated: 2026-11-26T01:51:31Z
asked: derived
batch: [T-5596, T-5606, T-5645, T-5671]
---
# Batch: Self-healing refusals: when the guard o…; `sampo card list` and `--json` stop pri…; `sampo card call` prints a r…
## Raw request
> T-5596: PERFORMANCE: Self-healing refusals: when the guard or a gate refuses a call it names the exact corrected command, and where safe the PreToolUse hook rewrites the call through updatedInput instead of refusing: the pgrep self-match bracket (T-5500), a write target in a loop variable named literally. 251 flagged calls and 65 near-identical retries in the lead (~2M a day with kith)
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> T-5606: PERF: `sampo card list` and `--json` stop printing the whole deck: the default is the 12 cards that fit this repo, one 80-character line each with a "N more" tail, and --all prints the rest
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: callcards.py:1850 list prints every card: 15,283 bytes for 74 cards (about 4k tokens), `--json` 80,149 bytes (about 20k tokens; summary() at :382 carries each card's full inputs schema), `rank --json` for 5 cards 6,923 bytes (:1861); the only cap anywhere is k=5 in rank and pick (callcards.py:1723, :1739) and fm code's per-run offer memo (smith.py:4084, so the prompt line is stable inside a run but its order moves between runs with calls.jsonl pass rates, callcards.py:1730). No deck cap or area cap: cardauthor.py has none and the store grows (37 shipped in plugin/cards, 36 machine-local in state/callcards/cards). Repo fit comes from callcards.repo_files (:532) and each card.json `files` globs.
> CONTEXT: tier S
> DONE-WHEN: `sampo card list | wc -c` is under 2500 and its last line names `sampo card list --all` :: python3 plugin/tests/run.py test_callcards -k list_compact
> DONE-WHEN: `sampo card list --json` rows hold only name, purpose cut to 80 and read, the whole deck stays under 12 KB, and `sampo card rank --json` drops the inputs schema :: python3 plugin/tests/run.py test_callcards -k json_compact
> T-5645: PERF: `sampo card call` prints a read card's facts compactly and takes several files in one call, so a card costs the lead less than reading the file or `sampo outline`
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: py-outline on plugin/lib/sampo/callcards.py (98,904 bytes) prints 28,176 bytes through `sampo card call` (callcards.py:1937, json.dumps indent=2) but 2,678 bytes through the existing `sampo outline`; text() caps only Smith's read at TEXT_CAP 8000 (callcards.py:60, :1440) and the Bash envelope plugin/hooks/compact (LIMIT 6000, on) cuts after the fact; cmd_card call takes one NAME and one inputs object (callcards.py:1845-1940), so no multi-file call; research/callcards/slice.md Part 1c: cards raised tokens on 5 of 7 repos.
> CONTEXT: tier M
> NEVER: change the `--json` result shape
> DONE-WHEN: the py-outline call on the 98 KB file prints at most 3,500 bytes by default, a tail line names `--full`, and `--full` restores today's output :: test $(sampo card call py-outline path=plugin/lib/sampo/callcards.py | wc -c) -le 3500
> DONE-WHEN: `sampo card call py-outline --each a.py b.py` runs the card once per file in one call and prints both under one `--max-chars` budget, while `--json` keeps today's shape :: python3 plugin/tests/run.py test_callcards -k each_files
> T-5671: PERF: A read card copies only the files that can answer: `py-callers name=start_line --no-cache` finishes in 8 s or less (21 s now) @plugin/lib/sampo/callcards.py @plugin/cards/py-callers
> CONTEXT: (C60, saving 2) measured 2026-11-22 at load average 34: `sampo card call py-callers name=start_line --no-cache` took 21.1 s against grep at 0.013 s; its card.json scope is **/*.py and **/*.pyi, so _scope (callcards.py:583-608) reads up to MAX_FILES 3000 files into memory and copies them to scratch before the jail starts. Built already: result cache by file hash (callcards.py:1163), typed timeout (:44), session breaker (:52), idle priority for the session (cpu.py:16); not built: a global semaphore, a warm daemon, pinned clock and locale (_env, :1157). Tier hint: M.
> DONE-WHEN: a card may declare a text prefilter on an input (py-callers: name), so only files containing it enter the scope :: python3 plugin/tests/run.py test_callcards -k prefilter_scope
> DONE-WHEN: the cold call is bounded :: timeout 8 sampo card call py-callers name=start_line --no-cache
## Interpretation
Reading 1: do T-5596, T-5606, T-5645, T-5671 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6812. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5596: a pgrep/pkill -f that matches its own shell is rewritten through updatedInput to the bracketed pattern (pgrep -f 'fm check' becomes pgrep -f '[f]m check') in bypass mode, and the rewritten call passes the guard and _self_match — verify with `python3 plugin/tests/run.py test_self_heal -k test_pgrep_pattern_is_bracketed_by_rewrite`
- [ ] T-5596: where the rewrite does not apply (other modes, a pattern starting with a regex character, the pattern also held in other text) the refusal names the exact corrected command, not a general hint — verify with `python3 plugin/tests/run.py test_self_heal -k test_refusal_names_the_corrected_command`
- [ ] T-5596: a write target or sampo argument in a variable the line set to a literal: the guard's refusal prints the command with the value written in, only when the guard passes that command — verify with `python3 plugin/tests/run.py test_self_heal -k test_variable_refusal_prints_the_literal_command`
- [ ] T-5596: the existing refusals still refuse in the default mode — verify with `python3 plugin/tests/run.py test_hooks -k test_a_process_match_on_its_own_command_is_refused`
- [ ] T-5606: 'sampo card list | wc -c' is under 2500 for the shipped 74-card deck and its last line names 'sampo card list --all'; the existing list test still passes — verify with `python3 plugin/tests/run.py test_callcards -k list_compact`
- [ ] T-5606: 'sampo card list --json' rows hold only name, purpose cut to 80 and read, the whole deck under 12 KB, and 'sampo card rank --json' rows carry no inputs key — verify with `python3 plugin/tests/run.py test_callcards -k json_compact`
- [ ] T-5645: the py-outline call on the 98 KB file prints at most 3,500 bytes by default, a tail line names `--full`, and `--full` restores today's output — verify with `test $(sampo card call py-outline path=plugin/lib/sampo/callcards.py | wc -c) -le 3500`
- [ ] T-5645: `sampo card call py-outline --each a.py b.py` runs the card once per file in one call and prints both under one `--max-chars` budget, while `--json` keeps today's shape — verify with `python3 plugin/tests/run.py test_callcards -k each_files`
- [ ] T-5671: a card may declare a text prefilter on an input (py-callers: name), so only files containing it enter the scope — verify with `python3 plugin/tests/run.py test_callcards -k prefilter_scope`
- [ ] T-5671: the cold call is bounded — verify with `timeout 8 sampo card call py-callers name=start_line --no-cache`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5596: failing tests first in a new plugin/tests/test_self_heal.py (HookCase, plugin/tests/test_hooks.py:261; the existing pgrep cases are at test_hooks.py:3388-3430): the three tests the criteria name  <- CURRENT
2. [ ] T-5596: hooks.py: extract _known_literals(cmd) from _rm_var (hooks.py:4219-4254) and keep _rm_var's behaviour (python3 plugin/tests/run.py test_hooks -k rm_var if such tests exist)
3. [ ] T-5596: hooks.py: _self_match (hooks.py:4301) builds the bracketed command (first character of each alternative, plain characters only) and returns the allow 3-tuple when permission_mode is bypassPermissions, else the deny with the exact `pgrep -f '[f]m check'` line; reuse T-5593's decision print, so T-5593 lands first
4. [ ] T-5596: hooks.py: the block branch (hooks.py:3328) appends 'with the value written in: <cmd[:300]>' when _known_literals gives a different command and _guard_decision passes it (cost only on refusals)
5. [ ] T-5606: RED first: test_callcards list_compact (12 lines plus tail, --all prints every card, a small deck prints whole with no tail) and json_compact (row keys, byte bound, rank rows without inputs)
6. [ ] T-5606: callcards.py: brief_row() helper; cmd_card list reads suggest(root, 12) and prints the tail; --all and --json paths; rank --json uses brief_row; leave pick and summary() as they are
7. [ ] T-5645: `sampo card call` prints a read card's facts compactly and takes several files in one…
8. [ ] T-5671: A read card copies only the files that can answer: `py-callers name=start_line…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:31Z created
## Follow-ups captured
