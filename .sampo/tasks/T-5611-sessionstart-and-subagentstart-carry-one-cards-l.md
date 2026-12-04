---
id: T-5611
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: [T-5610]
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-11-30T12:02:26Z
builder: 2026-11-22T06:27:36Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|5376|721280
done_in: T-6813
---
# SessionStart and SubagentStart carry one `Cards:` line of at most 300 characters naming…
## Raw request
> FEATURE: SessionStart and SubagentStart carry one `Cards:` line of at most 300 characters naming at most 3 cards that fit this repo, in the slot macros.start_line uses, and a "new in your deck" tail only when the deck changed since the last session
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: hooks.py:1003 adds macros.start_line() (macros.py:79, 300-character cap) at session_start (hooks.py:803) and :7409 at subagent_context; no card line, no card field in plugin/hooks/statusline and no deck digest exist (hooks.py has no callcards import; _whats_new_note at hooks.py:1034 reports plugin updates only). The hand must be fixed and small (about 75 tokens a session) or it costs more than it saves; take it from the repo-fit matcher of the card-suggest task, not from the prompt, so the line is byte-stable across turns. Pilot evidence says offering cards without proof of use costs tokens (research/callcards/slice.md:198).
> CONTEXT: tier S; the statusline field is out of scope until the line shows a measured call rate
> DONE-WHEN: session_start's additionalContext holds one `Cards:` line of at most 300 characters naming at most 3 cards whose files globs match this repo, and none in a repo that matches no card :: python3 plugin/tests/run.py test_hooks -k session_card_line
## Interpretation
Reading 1 (chosen): callcards.start_line(root, new=False) returns one line of at most 300 characters, 'Cards: name (purpose cut), ... ; sampo card suggest', for at most 3 cards from callcards.suggest (T-5610) with per_family=1 so one md- card does not take all three slots (this repo has 11 md- cards matching 8,016 files against py- cards' 1,230), read cards first; '' when no card fits. session_start (hooks.py:803) adds it after macros.start_line at hooks.py:1003-1006 under the same guard (not a worker, not one-off) and subagent_context (hooks.py:7396-7410) adds it beside macros.start_line at :7409 (a builder keeps its own contract, hooks.py:7401). A 'new in your deck: A, B (+N)' tail appears at session start only when the sorted card names differ from the last session's (a small file state/callcards/deck-seen.json, written at session start only, never at SubagentStart). Because the fit is a count over up to 9,733 tracked files, the line is computed at most once per (deck stamp from callcards._stamp at callcards.py:203, mtime of the repo's .git/index) and cached in state/callcards/fit-cache.json, so session start reads a file. Reading 2 (ruled out): the statusline field (the request keeps it out of scope), and ranking by task text (no text at session start; the task-fitted section is T-5605's builder brief).
## Assumptions (confidence)
## Acceptance criteria
- [ ] session_start's additionalContext holds one 'Cards:' line of at most 300 characters naming at most 3 cards whose files globs match this repo, none in a repo that matches no card, and the 'new in your deck' tail appears once per deck change — verify with `python3 plugin/tests/run.py test_hooks -k session_card_line`
- [ ] the SubagentStart context of a scout or reviewer carries the same Cards: line within the 300-character budget and a builder's gets none — verify with `python3 plugin/tests/run.py test_hooks -k subagent_card_line`
## Non-goals
No statusline field, no matcher of its own (T-5610 owns callcards.suggest), no ranking by task text, no ledger via tag, no change to macros.start_line. The SubagentStart half also closes T-5605's second DONE-WHEN line (its subagent_card_line).
## Approach (options → choice → why)
Options. 1) callcards.start_line over suggest() with the fit cache and the deck-seen memo, wired at the two hook sites. Fails if: the line passes 300 characters on a deck with long purposes (test with 80-character purposes), a repo that matches no card gets a line, a second session start with an unchanged deck repeats the tail, or SubagentStart rewrites deck-seen. 2) rank over a fixed text such as the repo's name. Fails if: it is a lexical guess, not a file match. 3) use what exists: macros.start_line (macros.py:79) with the cards written as routines. Fails if: a routine is a sampo-do macro, not a read card, and it would make 'sampo do' list cards. 4) do less: name 'sampo card suggest' only. Fails if: the session names no card, and the lead still spends a call to learn any. Choice 1 (80%): reuses the matcher, the slot and the cap; about 75 tokens a session. The risk is value (research/callcards/slice.md:5, pilots unproven), bounded by the 300-character cap; it needs T-5610's suggest(), so launch after it lands and re-run 'sampo lane brief T-5611'; if suggest is absent at the base the builder stops and reports.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] RED first in plugin/tests/test_hooks.py: session_card_line and subagent_card_line tests (length cap, none when no card fits, tail once per deck change, builder skipped, SubagentStart leaves deck-seen alone)  <- CURRENT
2. [ ] callcards.start_line(root, new=False) with the fit cache and deck-seen memo; wire hooks.py:1003 and hooks.py:7409 inside try/except log_error; time the session-start addition and put the milliseconds in the evidence
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T06:07:16Z created
- 2026-11-22T06:27:32Z planned: it has criteria and steps
- 2026-11-22T06:27:33Z set depends_on=['T-5610']
- 2026-11-22T06:27:36Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5611.builder.md
- 2026-11-26T01:51:32Z batched into T-6813
- 2026-11-30T12:02:26Z done in T-6813 (batch)
## Follow-ups captured
