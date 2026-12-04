---
id: T-6598
type: FEATURE
tier: M
status: blocked
priority: normal
scope: [.sampo/README.md]
depends_on: []
source: steer
created: 2026-11-26T01:49:24Z
updated: 2026-11-27T09:06:24Z
asked: derived
batch: [T-3009, T-3043, T-3161, T-3351, T-3708, T-3885, T-4117, T-4136]
plan_verify: [python3 -m pytest -q]
builder_model: haiku
doors: [5]
door_seen: [73579f67f43a]
start_refused: T-6598 isn't planned enough to start: missing a cold rival read (a one-way step (untracked data, T-2342); sampo second rival T-6598), an Undo: line on step 5 (one-way, untracked data: 'Undo: cp -a SNAPSHOT/. .' with a SNAPSHOT that exists; 'none' and 'n/a' don't count) (sampo task set/ac/step, or /sampo:intake; sampo next says what's next)
---
# Batch: **Goal:** Every worker agent Sampo runs…; The website shows live progress for eve…; Remove every cap on card cou…
## Raw request
> T-3009: I want them to get to your level of ability on anything though, whatever it takes.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3043: also on the website i want to see progress of tasks, like training models, and such
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3161: you don't need to cap card limits, and you can generate thousands or tens of thousands of them as well, again, we want sampo to work with small models completely by itself, with your level of capability, so anything to do that
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3351: You might also want to update the system prompts and whatever, again, I shouldn't even need to ask you this
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3708: isnt rm helpful though? we don't want to directly disable it
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3885: and those macros should work for small models too, i dont know, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4117: refreshno, I meant training on the JARVIS sampo session, train the models on this PC, also, how are we going to make it so this works on every project right away, and doesn't need to run forever to classify tasks in new projects and what not
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4136: also not all subagents have to be fable, maybe just UI stuff and a few other things, but prefer cheaper subagent models, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1: do T-3009, T-3043, T-3161, T-3351, T-3708, T-3885, T-4117, T-4136 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6598. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3009: **Goal:** Every worker agent Sampo runs ("them") should deliver work at the level of the… works
- [ ] T-3043: The website shows live progress for every long-running task Sampo runs, such as model… works
- [ ] T-3161: Remove every cap on card counts in Sampo (per-run, per-deck, per-store, per-generation,… works
- [ ] T-3351: When a change alters behavior, naming, a model, a flag or an interface, update every… works
- [ ] T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,… works
- [ ] T-3885: Treat every Sampo macro (reusable prompt, command, skill or workflow template) as a… works
- [ ] T-4117: Train the models locally on this PC, using the JARVIS Sampo session data as the training… works
- [ ] T-4136: Do not default every subagent to the Fable model; treat Fable (`claude-fable-5-2`) as an… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-3009: **Goal:** Every worker agent Sampo runs ("them") should deliver work at the level of the…  <- CURRENT
2. [ ] T-3043: The website shows live progress for every long-running task Sampo runs, such as model…
3. [ ] T-3161: Remove every cap on card counts in Sampo (per-run, per-deck, per-store, per-generation,…
4. [ ] T-3351: When a change alters behavior, naming, a model, a flag or an interface, update every…
5. [ ] T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
6. [ ] T-3885: Treat every Sampo macro (reusable prompt, command, skill or workflow template) as a…
7. [ ] T-4117: Train the models locally on this PC, using the JARVIS Sampo session data as the training…
8. [ ] T-4136: Do not default every subagent to the Fable model; treat Fable (`claude-fable-5-2`) as an…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:49:24Z created
- 2026-11-27T04:53:59Z planning pass: scope .sampo/README.md
- 2026-11-27T09:05:29Z lane: ~/.claude/foreman.lanes/T-6598 on foreman/T-6598
- 2026-11-27T09:06:21Z lane removed: ~/.claude/foreman.lanes/T-6598; ended 1 leftover process: python3
- 2026-11-27T09:06:24Z blocked: fm run: its lane start was refused: T-6598 isn't planned enough to start: missing a cold rival read (a one-way step (untracked data, T-2342); sampo second rival T-6598), an Undo: line on step 5 (one-way, untracked data: 'Undo: cp -a SNAPSHOT/. .' with a SNAPSHOT that exists; 'none' and 'n/a' don't count) (sampo task set/ac/step, or /sampo:intake; sampo next says what's next)
## Follow-ups captured
