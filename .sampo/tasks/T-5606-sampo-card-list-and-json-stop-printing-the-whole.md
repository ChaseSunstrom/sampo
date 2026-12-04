---
id: T-5606
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: []
depends_on: [T-5610]
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-11-26T01:51:31Z
builder: 2026-11-22T06:15:25Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|5376|721280
batched_in: T-6812
---
# `sampo card list` and `--json` stop printing the whole deck: the default is the 12 cards…
## Raw request
> PERF: `sampo card list` and `--json` stop printing the whole deck: the default is the 12 cards that fit this repo, one 80-character line each with a "N more" tail, and --all prints the rest
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: callcards.py:1850 list prints every card: 15,283 bytes for 74 cards (about 4k tokens), `--json` 80,149 bytes (about 20k tokens; summary() at :382 carries each card's full inputs schema), `rank --json` for 5 cards 6,923 bytes (:1861); the only cap anywhere is k=5 in rank and pick (callcards.py:1723, :1739) and fm code's per-run offer memo (smith.py:4084, so the prompt line is stable inside a run but its order moves between runs with calls.jsonl pass rates, callcards.py:1730). No deck cap or area cap: cardauthor.py has none and the store grows (37 shipped in plugin/cards, 36 machine-local in state/callcards/cards). Repo fit comes from callcards.repo_files (:532) and each card.json `files` globs.
> CONTEXT: tier S
> DONE-WHEN: `sampo card list | wc -c` is under 2500 and its last line names `sampo card list --all` :: python3 plugin/tests/run.py test_callcards -k list_compact
> DONE-WHEN: `sampo card list --json` rows hold only name, purpose cut to 80 and read, the whole deck stays under 12 KB, and `sampo card rank --json` drops the inputs schema :: python3 plugin/tests/run.py test_callcards -k json_compact
## Interpretation
Reading 1 (chosen): 'sampo card list' (callcards.py:1850) prints at most 12 lines, 'name  read|write  purpose[:80]', the cards that fit this repo first (callcards.suggest from T-5610, which fills with non-fitting cards alphabetically when fewer than 12 fit, so a small test deck such as test_list_show_call_and_test at test_callcards.py:857 still shows 'shout'), then a last line 'N more: sampo card list --all'; '--all' prints every card as today. '--json' (callcards.py:1852) keeps the whole deck but each row is only {name, purpose[:80], read}, under 12 KB for 74 cards (80,149 bytes today because summary() at callcards.py:382 carries each full inputs schema); 'rank --json' (callcards.py:1866) drops inputs from its rows too. pick (callcards.py:1739, :1742) keeps the full summary: fm code needs inputs to call. Reading 2 (ruled out): capping --json at 12 rows; the DONE-WHEN says the whole deck stays under 12 KB, so tooling that lists the deck still sees every card.
## Assumptions (confidence)
## Acceptance criteria
- [ ] 'sampo card list | wc -c' is under 2500 for the shipped 74-card deck and its last line names 'sampo card list --all'; the existing list test still passes — verify with `python3 plugin/tests/run.py test_callcards -k list_compact`
- [ ] 'sampo card list --json' rows hold only name, purpose cut to 80 and read, the whole deck under 12 KB, and 'sampo card rank --json' rows carry no inputs key — verify with `python3 plugin/tests/run.py test_callcards -k json_compact`
## Non-goals
No new matcher (T-5610 owns callcards.suggest), no change to pick or fm code's offer memo (smith.py:4084), no ranker change, no deletion of cards.
## Approach (options → choice → why)
Options. 1) a second summary form (callcards.brief_row(card, score=None): name, purpose[:80], read, plus score for rank) used by list --json and rank --json, and the text list reading callcards.suggest(root, 12) with a tail line; pick and summary() unchanged. Fails if: sampo card list | wc -c is 2500 or more (12 lines at 110 characters is about 1,320), or the json deck is 12 KB or more (74 rows at about 125 bytes is about 9 KB), or fm code's offered() loses inputs (smith.py:4089 uses pick, which is untouched). 2) shrink summary() itself. Fails if: pick's rows lose the inputs schema fm code calls with, so the harness breaks. 3) use what exists: the existing k=5 cap of rank (callcards.py:1723). Fails if: it caps by relevance to a text, and list has no text. 4) do less: only cut purpose to 80 characters. Fails if: the text list stays 74 lines and about 7 KB, over the 2,500 byte bar. Choice 1 (84%): smallest change that meets both DONE-WHEN lines; needs T-5610's suggest(), so launch after it lands (or re-run 'sampo lane brief T-5606' then); if suggest is absent at the base the builder stops and reports rather than writing a second matcher.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] RED first: test_callcards list_compact (12 lines plus tail, --all prints every card, a small deck prints whole with no tail) and json_compact (row keys, byte bound, rank rows without inputs)  <- CURRENT
2. [ ] callcards.py: brief_row() helper; cmd_card list reads suggest(root, 12) and prints the tail; --all and --json paths; rank --json uses brief_row; leave pick and summary() as they are
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T06:07:16Z created
- 2026-11-22T06:15:22Z planned: it has criteria and steps
- 2026-11-22T06:15:23Z set depends_on=['T-5610']
- 2026-11-22T06:15:25Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5606.builder.md
- 2026-11-26T01:51:31Z batched into T-6812
## Follow-ups captured
