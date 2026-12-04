# Brainstorm — lens: blind spots

Answers first, from the blind-spots lens. The tasks behind the questions are T-6019, T-6024, T-6025, T-6028, T-6029, T-6031, T-6032 and T-6036.
- **Which chore should the no-lead harness target first?** Hand closes. About 49 lanes are stuck on them, and the failures are deterministic: missing audit lines, a bare file named in docs-impact, a missing smoke target.
- **Is report reading the lead's most expensive chore?** Unknown. No pack number separates it from relaying and polling, so measure that first.

Each idea below comes from asking the question that would have predicted one missed ask.

- **Submit verdicts through a tool call, not text** — FIX — value 5 — effort M — risk low — category: reliability
  Why: T-6028 and the pilot-parse bug lost every verdict for hours because two prompts contradicted each other. The question that catches this is "what text format does a model have to guess?" This replaces `auditrun.parse`, CLOSING and `_REVIEW_OUT`. Reviewers and builders call `sampo verdict submit` with a schema, so there is nothing to parse. Expected number: lost verdicts go from hours to 0.
  Done when: a reviewer reply in any prose format still yields a recorded verdict, and a schema-invalid submit is rejected inside the child's session.

- **Make every gate verdict tri-state, with no way to allow on unknown** — SECURITY — value 5 — effort M — risk med — category: gates
  Why: T-6025 shows a close gate that fails open when `lane_cut` is missing and keeps the first cut forever. The question is "what does each gate return when its input is absent?" This replaces ad hoc `except`/fallback branches. The gate API returns `Allow|Deny|Unknown`, and the chokepoint treats Unknown as park with a reason.
  Done when: a lint fails the build on any gate path that returns allow from a fallback, and a missing-input test parks the lane.

- **Resolve every path through one canonical resolver** — SECURITY — value 5 — effort M — risk med — category: guard
  Why: T-6019 found unexpanded `~` roots and a link scan capped by depth. The question is "do all guards see the same path?" This replaces per-guard normalization. One resolver does expanduser, realpath and the symlink closure, and guards may not call `os.path` directly.
  Done when: a fuzz corpus of path forms gets identical verdicts from every guard, and a grep lint finds no direct `os.path` use in guard modules.

- **Mine co-change contracts and block a land when one half moved alone** — FEATURE — value 4 — effort M — risk low — category: land gate
  Why: T-6024 turned trunk red because `landlock.writable_for` changed while `REVIEWED` and `state_write_pins.json` did not. The question is "what always changes together with this file?" This replaces reviewers remembering pins. The land gate mines co-change pairs from history (support ≥3, confidence ≥0.9) and fails a lane that touches one side only.
  Done when: replaying the T-5974 diff against the miner flags the missing pin edits before merge.

- **Generate pinned inventories from code, not by hand** — CLEAN — value 3 — effort M — risk low — category: tests
  Why: T-6024's pins and `REVIEWED` lists are hand-edited. This replaces them with a generator. The test compares generated output to the committed file, and the fix is one `sampo regen` that produces a reviewable drift diff.
  Done when: the pin tests carry no hand-maintained entries, and a drifting change fails with the regen command in the message.

- **Count and surface every silent truncation** — FIX — value 4 — effort S — risk low — category: observability
  Why: `_LINK_SCAN`/`_LINK_DEPTH` stop quietly, and `sampo shot` shows 9 of the Board's 14 panels (T-6029). The question is "what hard limit cuts off without saying so?" This replaces unlabelled limits with a registry of caps. Each cap emits a `truncated:<name>` event when hit, and the Board shows the counts.
  Done when: every numeric cap in `plugin/lib/sampo` is registered, and hitting one produces a visible marker.

- **Render each surface as a scene graph, with screenshots as a view** — FEATURE — value 4 — effort L — risk med — category: UI
  Why: T-6029 exists because Sampo can't see its own Board below the fold. This replaces pixel-only `shot` with a structured scene for the Board, statusline and notifications. Text, accessibility and screenshots are all derived from it, and tests assert the scene.
  Done when: the Board's 14 panels each appear in the scene dump, and a test fails when a panel disappears.

- **Track follow-up lineage as the real quality metric** — FEATURE — value 5 — effort S — risk low — category: metrics
  Why: T-6019, T-6024, T-6025 and T-6028 are all follow-ups to lanes that had already landed (T-5987, T-5974, T-5968, T-6011), yet the pack only counts review rounds (1.64). The question is "which landed lane did this ask repair?" This replaces rounds as the headline and adds escape rate per lane, per lens and per builder. Each escape is charged to the lens that should have caught it.
  Done when: the Board shows escapes per 100 lanes, linked by "follow-up to T-x", for the last 7 days.

- **Compile each fix diff into a defect-signature rule that runs tree-wide** — FEATURE — value 4 — effort L — risk med — category: quality
  Why: T-6019 is a sibling-site miss of T-5987. This replaces a reviewer's prose instruction to "sweep the class". The before/after diff is generalized into an AST rule, stored, and run on every train as a ratchet. Assumption: a diff-to-rule generalizer is feasible for simple patterns.
  Done when: T-5987's diff yields a rule that flags the T-6019 site on the old tree.

- **Trigger a structural brainstorm when fixes stop moving a metric** — FEATURE — value 4 — effort S — risk low — category: self-improvement
  Why: T-6036 shows the user had to ask for re-architecture after tokens stayed flat (lead −5%, builder +2%, reviewer +3%) through dozens of cost fixes. A flatline detector watches fixes filed against a metric and fires when 10 or more land with less than 5% movement.
  Done when: replaying last week's data fires it for tokens per lane without any user message.

- **Wild: Bounty hunt for sibling bugs** — FEATURE — value 3 — effort M — risk low — category: local models
  Why: wild. After each fix, free local models hunt overnight for the same defect family across the repo, and a confirmed find pays credit that lets that model run more bulk work. Assumption: the local 27B can reliably emit a failing test.
  Done when: each fixed family has a nightly hunt log with at least one confirmed or "none found" receipt.

- **Wild: Score a steer predictor against what the user actually sent** — FEATURE — value 4 — effort M — risk low — category: unspoken needs
  Why: wild. A model trained on past steers predicts the next follow-up for each landed diff. T-6019 to T-6036 are the held-out exam, and a lane lands only when the predictor has nothing to say.
  Done when: it recalls at least 3 of the 8 missed asks from the diffs of the lanes they followed.

- **Wild: Backtest an architecture change on last week's lane logs** — FEATURE — value 4 — effort L — risk med — category: measurement
  Why: wild. The user's rule demands proof that a change is better, so a counterfactual simulator replays the 390 lanes' stage and token logs under the proposed pipeline shape. A re-architecture is only built if the replayed numbers beat today's 1.5M tokens per lane.
  Done when: the simulator reproduces last week's actual median within 10% when fed today's pipeline.

Next question: Which of the 8 missed asks would a co-change miner, a tri-state gate or a canonical path resolver have caught before landing, and what is the miss rate per defect class?
Next question: What do the user's follow-up asks cost in tokens per landed lane compared with the 1.5M, and is that the largest hidden spend?
