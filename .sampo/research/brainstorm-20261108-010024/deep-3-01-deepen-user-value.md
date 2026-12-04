# Brainstorm — lens: deepen: user value

- **Lean receipt that closes the loop** — FEATURE — value 5 — effort M — risk low — category: lean/receipts
  Why: the request is "hooks fast, context small, guard intact", and the user's cache-read finding (70% of tokens, 278k median first-reply context) is only visible to them as a number. This grows "session-end lean receipt" and "plain-language lean verdict" into one receipt printed at close. It lists tokens added by hooks, tokens cut, p95 hook ms, and guard refusals with the one-key label.
  Done when: ending a session prints a ≤6-line receipt with hook tokens added, tokens saved, p95 ms and guard refusals, and a test fails if any figure is missing.

- **Set one lean budget that the hooks enforce** — FEATURE — value 5 — effort M — risk med — category: budget
  Why: combines the "one-number lean budget" and "snappiness dial" ideas. The user sets one number, e.g. 8k added tokens per turn and 50 ms p95. The hooks degrade in a fixed order (drop offers, then digests, then trim) and never touch the Ward. Assumption: the p95 budget is unknown (an open question), so it defaults to the measured p95 from `bench_hooks.py`.
  Done when: with the budget set to 1k, a bench session adds ≤1k hook tokens per turn and the Ward still refuses every case in its guard fixtures.

- **Make the Ward untrimmable by the lean system** — SECURITY — value 5 — effort S — risk low — category: guard
  Why: "context small" and "guard intact" pull against each other. Any lean path that shortens, caches or skips a hook could weaken the Ward. Add a canary fixture set of refusals that runs inside `bench_hooks.py` and `roundtrip.py`, so every lean change is checked against it.
  Done when: a deliberately injected "skip Ward when over budget" mutation fails the gates, and `bench guard --mutate` reports no survivors in the lean code.

- **Turn a repeated correction into a drafted patch and a fixture** — FEATURE — value 4 — effort M — risk med — category: corrections
  Why: this answers the left-open question about which of the user's top corrections have no fixture. Each steer already becomes a standing rule with a check (`fm decide --check`). Extend that so a correction repeated twice drafts both a rule patch and a failing fixture, filed as a task with red-first tests.
  Done when: replaying two same-meaning corrections from history files a task containing a test that is red before the patch and green after.

- **Replay the user's history through every self-edit** — SECURITY — value 4 — effort L — risk med — category: regression
  Why: Genesis and Kalevala edit their own framework. A self-edit that makes hooks slower or the Ward looser is the main risk of "recursively self-improves". Replay the last N real sessions' tool calls through the changed hooks. Compare refusals, added tokens and latency to the stored baseline.
  Done when: a self-edit that changes any past refusal verdict or raises p95 by more than the budget is blocked before merge, with a diff of verdicts.

- **Label a refusal at the block with one key and a safe rewrite** — FEATURE — value 4 — effort M — risk med — category: guard UX
  Why: combines "refuse with a safe rewrite", "label a refusal with one key" and the false-refusal appeal lane. When the Ward refuses, it prints the cause plus a safer equivalent command, and one key marks it a false refusal. A false-refusal mark can only add evidence and never loosens the Ward on its own.
  Done when: a refused `rm -rf` case shows a rewrite, and pressing the key stores a labelled case that appears in the next guard review and changes no rule automatically.

- **Capture oversized pastes at intake and pass a pointer** — PERFORMANCE — value 4 — effort S — risk low — category: context
  Why: the cache re-reads the whole context every turn, so one big paste costs the user on every later turn. Write pastes over a threshold to a file and put a 3-line summary plus the path in context.
  Done when: a 50k paste enters context as ≤300 tokens, the file holds it verbatim, and the agent can still open it.

- **Rank routines by turns × context and macro the top one** — PERFORMANCE — value 4 — effort M — risk low — category: macros
  Why: the user asked for calling cards and lean context. `sampo repeats` already finds repeated commands. Score each by turns × median context at the time, which is real cache-read cost, and draft the top macro each week.
  Done when: `sampo repeats --cost` lists routines sorted by tokens and the top one has a drafted calling card.

- **Give every permitted destructive verb an undo point** — SECURITY — value 4 — effort M — risk med — category: safety
  Why: "guard intact" is easier to trust if an allowed destructive command is reversible. Before any permitted delete, overwrite or reset, take a cheap snapshot (git stash ref or copied file) and print the one-line restore command.
  Done when: after an allowed `git reset --hard`, the printed restore command returns the exact prior tree in a test.

- **Wild: panic word that freezes everything** — FEATURE — value 3 — effort M — risk low — category: control
  Why: wild. A single word typed in the prompt pauses lanes, the drive, the night run and Kalevala sessions in one step. It leaves state intact and resumes with one command. This suits an unattended system the user is steering from outside.
  Done when: typing the word halts all running sessions within 5 s, and `sampo resume` restarts them from where they stopped.

- **Wild: a lean ghost that shows the session you would have had** — FEATURE — value 3 — effort L — risk med — category: receipts
  Why: wild. Replay a finished session in an off-the-record shadow with all Sampo hooks off. Show the real cost difference next to the actual cost, so the user sees what the discipline layer costs and buys, not just a claim. This also feeds the "bench vs plain" tasks that have no case corpus.
  Done when: a session produces a side-by-side of tokens, time and outcome against its shadow run.

- **Wild: weekly "what Sampo learned about you" page with one-click undo** — FEATURE — value 3 — effort M — risk low — category: transparency
  Why: wild. Sampo now drafts skills, rules and macros on its own, which the user didn't ask to approve one by one. A weekly page lists every learned rule, skill and preference with the evidence behind it. A single click reverts any of them.
  Done when: the page lists all auto-created items from the week, and clicking revert removes one and records why.

- **Alarm budget for false alarms** — FEATURE — value 3 — effort S — risk low — category: trust
  Why: answers the open question about false-alarm cost. Count each interruption the user dismisses. When dismissals exceed a weekly number, Sampo makes that check quieter (summary instead of interrupt) and records the downgrade. Safety checks on the Ward are exempt.
  Done when: five dismissals of a non-Ward alert in a week switch it to a digest line, and a Ward refusal never downgrades.

Next question: Which hook adds the most tokens per turn today, and is that measured per hook or only in total?
Next question: Has any lean change ever been rolled back because it weakened a guard case, and does the record exist to test against?
