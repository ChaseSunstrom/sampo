---
name: coverage
description: Use whenever you plan a task or are asked for "all", "every" or "a ton": map the whole space first.
---

# Sampo: cover the whole space

Loaded at the plan of an M or L task, and on a request for everything. The first three items that come to mind are the likeliest and the least useful. Map the space, then choose from it; and cover what the user did not say, because the unasked need is where a finished task most often fails them.

The checklist behind step 3, the stopping rules and the habits are in `references/procedure.md`. Read it at the plan, and after a compaction, re-read only your step's `##` section (`grep -n '^## '` lists them): this stub keeps the core.

## The core

1. **Write the space before the first item**: one line naming what is covered, then its axes (the things, the actors, the states, the ways each fails). The empty cells of that grid are the findings.
2. **Enumerate from the source, not from memory**: `sampo sym PATH:NAME` for callers, `sampo graph blast PATH` for what a change touches, `sampo map` for the layout, a grep for each spelling. For an open request, `sampo mission --request` and `sampo ideas --pack FILE --lens grid`.
3. **Name the unasked needs**: what keeps working for what already worked (callers, saved data, an alias); the empty, huge, repeated and concurrent case; the failure path and how the user undoes it; the docs, tests and migrations made stale; who else reads it.
4. **Reason in rounds until the grounded yield runs dry**: each round sees everything so far and adds only grounded, new items. A round adding fewer than three is dry; an ungrounded idea is marked unverified or left out.
5. **Show the whole map, then cut**: every cluster stays visible with its mark (build, defer, skip and why).
6. **Every item gets a check**: a criterion or a test, or it is out of scope in the brief's non-goals.

## The rest

When to stop and when to go wide, and the habits (search for the opposite, count at the end, say what was not covered) are in `references/procedure.md`.
