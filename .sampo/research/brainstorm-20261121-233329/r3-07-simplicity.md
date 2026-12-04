# Brainstorm — lens: simplicity

- **Make every card return a patch or a fact, nothing else** — CLEAN — value 4 — effort M — risk med — category: card contract
  Why: results today are six typed kinds, and "make apply atomic and crash-safe" is already a separate open idea. If a generator can only emit a unified diff or a facts blob, apply becomes `git apply --check` plus the checker, and crash-safety and undo come for free.
  Done when: a card whose generator writes a file directly is rejected at admission, and `sampo card undo` reverts an applied call using only the stored patch.

- **Cap the deck at 60 cards with a swap rule** — CLEAN — value 4 — effort S — risk low — category: catalogue size
  Why: the pack shows 37 built-in and 36 authored cards with no calls ever recorded, plus 92 pending requests. "Cap the catalogue's footprint in context" caps bytes, not count. A fixed count turns "add a crap ton" into "add one, retire the weakest", which keeps the library usable.
  Done when: `sampo card grow` refuses a 61st card unless the draft beats the lowest-value card's recorded calls or bench lift, and names the card it retires.

- **Replace the ranker with an area/verb path** — CLEAN — value 4 — effort M — risk med — category: discovery
  Why: `pick()` ranks cards and a miss files a request. Naming cards `py/outline`, `css/audit` and `release/bump` makes lookup a directory listing that a 3B model or Claude can read in one line each. The coverage grid's area × stage already gives the tree. wild
  Done when: `sampo card ls py/` lists the Python cards, and the ranker is deleted with the bench pass rate unchanged.

- **Let examples be the tests** — CLEAN — value 3 — effort S — risk low — category: card format
  Why: card.json already holds examples and a separate tests.json holds cases, so two files say the same thing and can drift. Collapse them to one source that is also the few-shot block shown to local models. assumption: the two currently overlap in most cards.
  Done when: no card has a tests.json, `sampo card test` runs the examples, and the bench numbers are unchanged.

- **Print the fix line in every gate failure** — FEATURE — value 5 — effort M — risk low — category: reach
  Why: the user's recurring pain is red-trunk classes such as the docs cap and import-time regex compiles, plus hand-run commands the land waits on. A failing gate that prints the exact `sampo card call …` line needs no nudge hook, no MCP and no brief. Any harness reads it because it is plain stderr.
  Done when: a seeded docs-cap failure ends with one copy-pasteable card call that clears it, and a test asserts the line is present for each gate that has a card.

- **Merge card, do-routine and skill listings into one `sampo ls`** — CLEAN — value 4 — effort M — risk med — category: vocabulary
  Why: the pack names three overlapping systems: `sampo do` macros, cards and skills. A user or model who must choose between them will use none. One listing with one line per entry, and the kind shown as a suffix, is the fewest ideas to learn. assumption: the routine and skill formats can be read by one lister without migrating them.
  Done when: `sampo ls` shows all three kinds, and the session-start text names one verb for finding work.

- **Make one bar for admission, with no size tiers** — CLEAN — value 3 — effort S — risk low — category: admission
  Why: "tier each card by model size" adds a dimension to every card. A single rule is simpler: a model card is admitted only if the weakest local model passes its examples, so every larger model can use it too.
  Done when: admission runs the examples against the smallest configured local model, and a card that fails there is rejected with the reason.

- **Fold ledger, quarantine, SLO and jail checks into one `sampo card doctor` line** — CLEAN — value 4 — effort S — risk low — category: observability
  Why: earlier ideas each add a separate doctor check: the ledger, Landlock, per-card SLOs, quarantine. The user will read one line. Show a single green or red status, with the sub-checks behind `--why`.
  Done when: `sampo doctor` shows exactly one card row, red if any sub-check fails, and `sampo card doctor --why` lists the failing sub-check.

- **Make new cards disposable until used twice** — FEATURE — value 4 — effort M — risk low — category: lifecycle
  Why: 92 requests and 53 local-writer drafts show that creation is cheap and maintenance is the cost. A card born in scratch and deleted after 7 days unless a second real call keeps it means the catalogue only holds proven cards. wild
  Done when: a drafted card unused for 7 days is gone from `sampo ls`, and a card called twice is promoted to the store with its ledger rows.

- **Expose cards to Claude as one MCP tool, `sampo(verb, args)`** — FEATURE — value 4 — effort S — risk med — category: reach
  Why: `sampo mcp` has no card tools, and earlier ideas propose `card_list` and `card_call`, or two meta-tools. One tool whose first argument is the verb path costs the least context, and listing is just `sampo("ls")`. assumption: the MCP server can route a verb string to the existing CLI safely.
  Done when: a Claude session can list and call a card through that single tool, and the tool schema is under 300 characters.

- **Generate card.json from the generator's type hints and docstring** — CLEAN — value 3 — effort M — risk med — category: authoring
  Why: authors write purpose, inputs schema and examples by hand, and the local writer gets them wrong. Deriving the schema from a typed function means one file to write, and the schema cannot disagree with the code. assumption: py cards cover most of the library; templates and model cards keep a manual manifest.
  Done when: a py card with only `gen.py` and examples passes `sampo card test` with an inferred inputs schema.

- **Ship every card with a one-line "by hand" equivalent, and block cards that have none** — FEATURE — value 3 — effort S — risk low — category: trust
  Why: the owner asked that cards be "actually used". A card you can't explain in one shell line is probably too clever, and the line lets a model fall back when the jail is unavailable. wild
  Done when: `sampo card show NAME` prints the equivalent line, and admission rejects a card without one.

- **Delete the card feature for any harness that has not called one in 30 days** — CLEAN — value 2 — effort S — risk med — category: subtraction
  Why: the pack's honest finding is zero calls and cards invisible to Claude Code sessions. If the first surfaces added still show nothing after a month, the next step is to stop paying for them rather than add a fifth surface. wild
  Done when: a scheduled check lists surfaces with zero real calls in 30 days, and each one gets a removal task with the data attached.

Next question: Which single existing code path, such as a failing gate or the session-start text, already reaches every harness and could carry a card name without any new hook?
Next question: What is the smallest count of real calls per week at which the user would say cards "are used", so that every other idea can be measured against one number?
