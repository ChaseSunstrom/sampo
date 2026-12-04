# Brainstorm — lens: user value

- **Ask the repo, cite the lines, file nothing** — FEATURE — value 4 — effort S — risk low — category: read-only answers
  Why: assumption: a question about the repo or the tower's state today either files a task or gets no answer. A read-only verb that answers from the map and cites `file:line` would make the repo answerable without starting work.
  Done when: a question returns `file:line` citations and leaves `.sampo/tasks/` byte-identical.

- **Make every log line a link you can ask about** — FEATURE — value 4 — effort M — risk low — category: explain moments — wild
  Why: assumption: the Board shows events the user can see but not question. "Why did this start" and "why is nothing happening" exist as verbs, not as a click on the line in question. Turning each event id into a permalink that opens a grounded thread would meet the question where it arises.
  Done when: selecting an event id opens a thread whose first reply cites that event and its one-line cause from the ledger.

- **Turn a screenshot into a failing test** — FEATURE — value 4 — effort M — risk med — category: bug intake
  Why: assumption: the repro intake in the pack is text (stack traces, issues). A screenshot of an error dialog or a broken layout often carries the bug the user actually saw.
  Done when: a PNG of a known error produces a red test in a lane, and the image path appears in the task's brief.

- **Give every state a word and a shape, not only a colour** — CLEAN — value 3 — effort S — risk low — category: accessibility
  Why: evidence: the Board colours cells by kind, and an idea in the pack already concerns the pane's colours. Colour-only states fail colour-blind users and plain terminals.
  Done when: `sampo watch --plain` on the snapshot fixture, with ANSI stripped, still names every state.

- **Draft a heads-up for whoever's code a change touches** — FEATURE — value 3 — effort S — risk low — category: collaboration
  Why: assumption: a change to a file another person wrote surprises them after merge. Git blame already names them, so the draft costs little.
  Done when: a fixture change to another author's file writes one draft under `.sampo/drafts/` and sends nothing.

- **Ship each unattended change as one carryable patch** — FEATURE — value 3 — effort S — risk low — category: portability
  Why: assumption: the user may want the work in another checkout or on another machine, and land-only output stays where it was made. This is distinct from the self-edit patch series.
  Done when: a lane's output applies with `git apply --check` in a fresh clone of its base commit.

- **Answer in the user's language and keep the English record** — FEATURE — value 3 — effort M — risk med — category: language
  Why: assumption: steers and asks may arrive in a language other than English, but the audit trail has to stay in one language.
  Done when: a Spanish steer gets a Spanish reply, and an English restatement is stored with the decision.

- **Bring your own inbox as a read-only queue** — FEATURE — value 3 — effort M — risk med — category: intake
  Why: assumption: the user already keeps intent in an issue tracker or a to-do file, and re-typing it is friction. The queue in the pack starts empty.
  Done when: a fixture issue list appears as queue items, and no write reaches the tracker.

- **Let a teammate steer one lane and nothing else** — FEATURE — value 2 — effort M — risk med — category: pairing
  Why: assumption: a second person with a scoped link may want to nudge one lane without seeing or touching the others.
  Done when: a scoped link delivers a steer to its own lane and is refused for every other lane, checked by test.

- **Shadow the user's own edits and offer the test they forgot** — FEATURE — value 4 — effort M — risk med — category: ghost pairing — wild
  Why: assumption: the user edits by hand between tasks. Sampo could watch the diff, draft the missing test or call site, and offer it without applying anything.
  Done when: a hand edit that adds a function with no test yields one drafted test file, and it is applied only after a yes.

- **Ask for the explanation before a merge and keep it as the commit body** — FEATURE — value 3 — effort S — risk low — category: understanding — wild
  Why: assumption: a change the user can't explain is one they won't own later. Their own explanation, typed or spoken, becomes the record. The gate also keeps a one-word reply from passing.
  Done when: a merge gated on an explanation writes that text as the commit body, and a reply under ten words is asked again.

Next question: which of these asks does a stranger, rather than the owner, make first, and what does the tower answer in its first minute?
Next question: what would the user see on a phone in the first thirty seconds after a night's run, and which of these ideas would they reach for before opening the Board?
