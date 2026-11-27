---
name: problem-solving
description: Use whenever a fix failed twice or you ask why: rank causes, probe the cheapest first.
---

# Sampo: solve the problem, not the symptom

Loaded when a step's second run failed, or a "why" needs a real answer. Two failures mean the model of the problem is wrong, so another edit is the wrong next move. Think first, cheaply, in this order.

The full procedure, with every stop rule and habit, is in `references/procedure.md`. Read it before any step, and after a compaction, re-read only your step's `##` section (`grep -n '^## '` lists them): this stub keeps only the core.

## The core

1. **Read it two ways.** Say the problem as the error states it, then as the user needs it. Readings that disagree: `sampo oracle` against the criterion, then pick one in writing.
2. **Decompose** into the smallest parts that can each be true or false. Mark which you have seen work and which you only believe; the cause is in the believed ones.
3. **Rank at least three hypotheses**, most likely first, each with the one command that would show it false: `sampo task hypo ID add "<claim>" --probe "<cmd>"`. Include one unlikely one and one about the setup.
4. **Run the probes one at a time** and record each: `sampo task hypo ID mark N ruled-out --run "<cmd>"` (or `confirmed`). Never change code and probe in one run.
5. **Bisect when the space is ordered**: in time (`sampo bisect`), in the change (`sampo whyred "<cmd>"`), in the data, or in the code path.
6. **Invert**: ask what would have to be true for this to be impossible, and check it.
7. **Fix the cause, test first**: red on the old code, green on the fix (`sampo task prove ID --run "<cmd>"`), then `sampo graph blast PATH` for where else the same cause sits.

## Stop rules

The stop rules, the habits that shorten the search and the pointer to `sampo:debug-test` are in `references/procedure.md`. In short: a confirmed hypothesis gets fixed; four failed runs with no hypothesis left get `sampo task block ID "<why>"`; a probe that needs the user or production gets one question.
