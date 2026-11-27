# Sampo: cover the whole space, the detail

Paths in this file are relative to the skill folder.

SKILL.md is the stub for this skill and names this file; its six core steps are in the stub. This file holds only what the stub leaves out: the checklist behind step 3, the round rule behind step 4, when to go wide, and the habits.

## Step 1 and 2, in practice

- A grid of thing × actor × failure has cells nobody named; the empty cells are the findings.
- A list written from memory is a first draft: take the repo's own list, then cross it with the actors and failure modes.

## Step 3: the unasked-needs checklist

For each item ask what the user would be angry to find missing, without having said it:

- it keeps working for what already worked (callers, saved data, old files, an alias);
- the empty, the huge, the repeated and the concurrent case;
- the failure path: what the person sees when it goes wrong, and how they undo it;
- docs, tests and the migration that the change makes stale;
- who else reads this (another tool, a script, the next session).

Write the ones that matter into the plan as steps or criteria. Drop the rest with a word of why.

## Step 4: what counts as grounded

A round adds only what it can ground: a file read, a command run, a quote from the request. An idea that cannot be grounded is not covered; it is guessed, so mark it unverified or leave it out.

## When to stop and when to go wide

- A small, concrete ask ("rename this flag") needs steps 1 and 3 only, in a minute: the callers, and what breaks if one is missed.
- "All", "every", "a ton of", "fully featured": go wide, in rounds. Capture what you will not build now (`sampo capture "<idea>"`) so it is kept, not lost.
- Stop at the user's stated end (a number, a date, a named list). With none, stop when a round is dry, not when you are tired.

## Habits

- Search for the opposite: what is the one case that would make the list wrong?
- Count at the end: items listed, items checked, items cut with a reason. The three must add up to the space.
- Say in the report what you did not cover and why, in one line each.
