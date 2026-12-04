# Brainstorm — lens: blind spots

- **Verify premises when an item is captured** — FIX — value 4 — effort S — risk low — category: intake
  Question missed: "Is the problem real on HEAD right now?"
  Why: Several items were dropped after filing: "green on HEAD", "premise refuted by review", "measured, not built". Each cost a lane or a review before anyone noticed.
  Done when: capturing a FIX or "baseline red" item reruns its stated reproduction, and an item that comes up green on HEAD is held with the output instead of entering the queue.

- **Turn every number in an ask into a close-time assertion** — FEATURE — value 4 — effort M — risk med — category: acceptance
  Question missed: "Which quantities did the user state, and did the output match them?"
  Why: The user had to say "there's only 2, instead of all 9". Other asks name counts too: five panels, eight kinds, 30 instances, 3/2/1 columns.
  Done when: an ask containing "all 9" or "five new panels" yields a checklist of counted claims, and `task finish` fails when the rendered or listed count differs.

- **Run `sampo which` against the user's own phrasings** — FEATURE — value 4 — effort S — risk low — category: discoverability
  Question missed: "Can the user find a capability by asking for it the way they talk?"
  Why: "does sampo not natively use embedding/reranking?" shows the user can't tell what Sampo already does. `which.py` is lexical, and nobody has measured it against their real words.
  Done when: a bench takes the "asked" corpus phrasings with their intended verbs and reports top-1 and top-3 hit rates, and every miss files a synonym or card fix.

- **Check README and site claims against reality** — SECURITY — value 4 — effort M — risk low — category: honesty
  Question missed: "Which sentence we publish is not enforced by anything?"
  Why: The README promises "plans before it edits", "proves its work with commands it really ran" and "works through the queue". The user finds gaps by asking, for example about semantic retrieval.
  Done when: each claim maps to a named test or probe, and `doctor` lists any claim with none.

- **Archive every measured claim and re-run the archive on a schedule** — PERFORMANCE — value 5 — effort M — risk low — category: regression
  Question missed: "Which past fix has a measurement that nobody re-runs?"
  Why: The user asked why CPU is still a problem when it was "fixed like 600 tasks ago". Each fix cut one cost and nothing re-measured it.
  Done when: closing a task that claims a number stores its measuring command and value, and a nightly job re-runs them all and files any drift past tolerance.

- **Make the inbox and state size count as budgets** — CLEAN — value 3 — effort S — risk low — category: attention
  Question missed: "Which unbudgeted resource is quietly growing?" Candidates are VRAM, the 2.4 GB state, the 325-item inbox and the user's attention.
  Why: CPU only got a budget after the user complained. Inbox count and state size have no ceiling.
  Done when: `sampo doctor` prints each resource with a cap and a trend, and crossing a cap files one consolidated item.

- **Catch model and runtime mismatches before pulling** — FIX — value 3 — effort S — risk low — category: local models
  Question missed: "What does our runtime version silently not support?"
  Why: LFM3-1.7B won't load on the installed llama.cpp, and num_ctx was silently truncated. Both were found by trying and failing.
  Done when: before a model is pulled or benched, a check compares the model's architecture and required runtime against the installed Ollama and llama.cpp. A mismatch is written to not-yet.md with the blocker.

- **Count what the user types by hand after "done"** — FEATURE — value 4 — effort M — risk med — category: handoff
  Question missed: "What did the user have to do after Sampo said finished?"
  Why: The risk off-switch had to be user-typed. "I shouldn't even need to say stuff like that" came after a close.
  Done when: the first user message after a close is classified as correction, new ask, or silence, and a weekly count by class shows which closes didn't hold.

- **Snapshot every surface at ship and diff against an approved baseline** — FEATURE — value 4 — effort M — risk med — category: visual QA
  Question missed: "Has anyone but the author looked at each surface this week?"
  Why: The user caught an empty grid slot in the pane, and the Board has many panels across projects. T-3755 covers new UI work, not drift in existing surfaces.
  Done when: ship screenshots the pane, Board and site, and flags any region that changed without a task touching it.

- **Detect silently degraded model replies** — FIX — value 3 — effort S — risk low — category: local models
  Question missed: "Which replies came back truncated, empty or looping while looking fine?"
  Why: num_ctx truncation went unseen for a long time. Output-side cutoffs and thinking-token exhaustion are the sibling class.
  Done when: every model call logs its stop reason, and `louhi` reports the share ending in length, empty or repeat, with a failing bar above a threshold.

- **wild — Anniversary audit: re-ask every closed FIX at 100, 300 and 600 tasks later** — FEATURE — value 4 — effort M — risk low
  Why: wild. This uses the "fixed 600 tasks ago" phrase. A local model re-runs the original reproduction on a rotating sample of old fixes and reports which have regressed.
  Done when: each night one old FIX is re-verified, and a regression files a task that links the original.

- **wild — Time-capsule twin: run Sampo from 600 tasks ago against HEAD on the same exam** — PERFORMANCE — value 4 — effort L — risk med — category: baseline
  Why: wild. The user's belief that "it was fixed" is a claim about the past, and a frozen build is the one proof of it. It also gives the "decider beats plain" claim a second baseline.
  Done when: a pinned old checkout and HEAD run the same bounded scenarios and print a CPU and pass-rate table.

- **wild — Interrogator in the user's voice: ask "how come you never…?" of every capability in comparable tools** — FEATURE — value 4 — effort M — risk low — category: gap discovery
  Why: wild. A local model reads the user's last 90 days of asks to learn their phrasing, then asks that question about each item in a best-in-class capability list. Only answers that come back "never" are filed.
  Done when: a weekly run produces a ranked list of missing capabilities, each with the user-style question that would have exposed it.

Next question: Which of the user's recurring complaint phrases ("I shouldn't need to say", "like 600 tasks ago", "how come you never") have no detector, and what does each one mean for the work around it?
Next question: What would a user with 15 briefs and a fresh install see on day one that this box's 3,700 tasks hide?
