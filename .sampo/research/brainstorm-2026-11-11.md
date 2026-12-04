# Brainstorm 2026-11-10/11 (T-4171): massive improvements in thinking, foresight, speed, cost

Source: `sampo ideas --model local --rounds 4` on the pack with this session's findings; 412 distinct titles (ideas.md in research/brainstorm-20261110-232436). A local model grouped 357 of them into 139 chunk groups (45 titles in one chunk went unread: its JSON did not parse; the merge pass failed the same way, so I merged the groups by hand). Grounded against the code by grep and by what this session read.

| # | Capability (ideas) | Grounding | Value | Effort | Mark |
|---|---|---|---|---|---|
| A | "Done" needs proof on the real surface; fixed claims re-probed later (~20) | partial: evidence gates run commands, none requires the user-visible surface; canary: selfcheck.unshipped found | 5 | L | build: T-4188, T-4189 |
| B | Forecast the user's next steer and act on it; "caught before you noticed" card (~15) | partial: foresight.local_predict guesses the next request's type/paths/words, scores it, acts on nothing; canary: foresight.prediction_tick found | 5 | L | build: T-4185 |
| C | A steer becomes a standing rule plus a check at the decision moment (~14) | built: core.steer_rules, steer_checks (T-2167); missing only the measure of whether it works | 3 | M | covered by T-4181 |
| D | Local-first execution, verifier-gated escalation, best-of-N locally (~35) | partial: sampo code + escalate path; lanes.race is Claude-only; no local best-of-N with a hard verifier; canary: lanes.race found | 5 | M | build: new task (local best-of-N), under T-4168 |
| E | Idle capacity is work, not waiting (~8) | partial: hooks.lanes_free, drive; the lane gate refused itself (T-4175, in the land) | 4 | S | covered: T-4175 |
| F | Mid-turn messages are interrupts; a re-ask is a trust failure answered with evidence (~7) | new for re-asks (no repeat detection); mid-turn note planned | 5 | M | build: T-4188 (repeats), T-4182 |
| G | Track "Next:" promises and reclaim dropped ones (~5) | built: cli.capture_promises | 2 | - | skip: built |
| H | Controls clear themselves: pause knows who set it, expires, stale state named (~6) | new; canary: core.panicked found | 4 | M | build: T-4190 |
| I | Cost and time per finished task, live, with a regression alarm (~10) | partial: sampo cost totals; no per-configuration comparison | 4 | M | build: T-4135 (already queued) |
| J | Risk budget counts real dangers, not guard parse gaps (~4) | not checked in code this pass; the budget is off on this project by the user's word | 2 | S | skip for now: unclear, no canary run |
| K | Three steers of one class in 7 days files a meta-task: why did the existing mechanism fail (~3) | new: nothing reads steers by class over time; canary: core.steer_rules found | 5 | S | build: new task on T-4181's rows |
| L | Distil frontier traces from real tasks into local-model context (~6) | partial: misses become card requests (T-3488); traces themselves unused | 4 | M | build: new task, under T-4168 |
| M | Fewer verbs, panels and mechanisms (~13) | real: selfcheck holds 10 hand-written checks, 544 inbox items; nothing is ever cut on evidence | 4 | M | build: new task: cut what the meter shows no effect for |
| N | One agent state across machines (~5) | built: sampo sync, bus | 2 | - | skip: built |
| O | Trust receipts and reasoning traces on the Board (~10) | partial; the useful part is B's "caught before you noticed" count | 2 | M | skip: falls out of B |
| P | Test selection from the diff (~4) | built: sampo check --affected | 1 | - | skip: built |
| - | 45 unread titles | not grouped | - | - | open: re-read when small-model JSON is reliable (T-4183 follow-up) |

Yield: the run mostly restated the pack. Three ideas were new to me and survive grounding: K (recurring-class meta-task), D's local best-of-N with a hard verifier, M (cut mechanisms on evidence). The rest map onto tasks made from my own read of the user's messages.

Next question: which of Sampo's existing thinking mechanisms (foresight, steer exam, blind-spot lens, selfcheck's ten lines) has ever changed what the agent did next, by the ledger?
