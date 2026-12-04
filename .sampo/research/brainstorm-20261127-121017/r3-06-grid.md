# Brainstorm — lens: grid

- **Redact private strings from every prompt before a cloud model sees it** — SECURITY — value 4 — effort M — risk med — category: outbound privacy
  Why: cell lane brief × agent × unsafe. The pack shows redaction only on repo-bound writes (redact_local) and a leak check only on outgoing diffs. Lane briefs and pilot prompts that carry state-folder text may go to Claude unchecked. assumption: prompts are not scanned on the way out.
  Done when: a test plants a private token in a lane's state folder, builds the brief, and asserts the outbound prompt has it removed or the call is refused.

- **Make the read-only proof unable to reach os through pathlib** — SECURITY — value 5 — effort M — risk med — category: sandbox escape
  Why: cell read-only proof × agent × unsafe. T-7231 shows `Path(x).parser.sys.modules['os'].remove` reaches os, and other Path attributes do the same. A proof that is meant to be read-only can delete files.
  Done when: a corpus of at least 10 escape payloads (Path.parser, sys.modules, __import__ through Path attributes) each fails to delete a file under the proof, and the corpus runs in CI.

- **Keep the raw reply of every lost brainstorm lens and re-parse it offline** — FIX — value 4 — effort S — risk low — category: child output parsing
  Why: cell brainstorm child × other agents × wrong. The reliability lens lost its whole output ("no ideas in the required format") though the reply had idea lines, and the raw reply was not kept, so the loss could not be re-checked.
  Done when: a saved failing reply parses to at least one idea in a fixture test, and any lens that fails its parse leaves its raw reply on disk.

- **Give each held lane one plain sentence and its next action on the Board** — FEATURE — value 5 — effort S — risk low — category: held-lane clarity
  Why: cell web Board × user × unclear. 27 lanes sat on "not reviewed [lane pilot: not started]" with no reason in words and no action. The user had to read logs to learn what was wrong.
  Done when: a fixture with one held lane per refusal code shows a sentence and an action beside each, and no bracketed code appears in the Board text.

- **Give each held lane a time-to-next-check on the Board** — FEATURE — value 3 — effort S — risk low — category: held-lane timing
  Why: cell web Board × unattended run × slow. T-7386 and others waited hours with no sign of when the runner would look again. assumption: the runner's retry timing is known in state, though the Board does not show it.
  Done when: each held lane shows the time of its next automatic check, and that time moves forward after the check runs.

- **Board first paint under 200 ms with live updates** — PERFORMANCE — value 3 — effort M — risk low — category: Board responsiveness
  Why: cell web Board × user × slow. assumption: the Board rebuilds from the full state each refresh, which will slow as lanes accumulate (about 100 items at the pilot stage in the pack). No timing is in the pack.
  Done when: with a fixture of 300 lanes, first paint takes under 200 ms and a one-lane change arrives as a diff in under 1 s.

- **Turn every grid cell into a named test a lane must fill** — FEATURE — value 4 — effort M — risk low — category: product coverage gate
  Why: cell every surface × every actor × every failure. The pack has no product-level grid. Empty cells are invisible, so a missing path (for example, no held-lane explanation on the phone) gets no test. The standing Genesis coverage rule covers tower cells, not the product.
  Done when: `sampo grid check` lists each empty surface × actor × failure cell by name, and a lane that adds a cell's test turns that cell green.

- **Wild: Draw the pipeline as a live grid where each cell is one lane** — FEATURE — value 3 — effort M — risk low — category: visual pipeline
  Why: cell web Board × user × unclear (wild). Stages and lanes are currently lists and panels; a grid with each cell coloured by state shows a pile-up at a glance. assumption: a grid view reads faster than the nine panels for a pile-up.
  Done when: a 16-lane fixture renders one cell per lane, each coloured by its state, and a stalled lane's cell changes colour.

- **Wild: Let thumbs on grid cells set the next lanes' priority** — FEATURE — value 3 — effort L — risk med — category: user steering
  Why: cell web Board × user × missing (wild). The user steers by writing asks; a thumbs-up or -down on a cell would tell the runner which failure matters without a message. assumption: the user will rate cells often enough to change priority.
  Done when: a thumbs-down on a cell raises the priority of that cell's open task in the queue, and the change shows in the queue view.

- **Wild: Predict the next red cell from last week's grid and pre-stage its fix** — FEATURE — value 2 — effort L — risk high — category: predictive repair
  Why: cell every surface × unattended run × wrong (wild). The runner's history of reds is in state; a forecast could start the likely fix before the red lands. assumption: red cells repeat in patterns.
  Done when: on a replayed history, the forecast names the next red cell at least once in the top three, and any pre-staged fix stays unlanded until its gate passes.

- **Wild: Let a stuck lane file its own failure as a short verse for the morning page** — FEATURE — value 1 — effort S — risk low — category: unattended narration
  Why: cell lane × unattended run × unclear (wild). A verse is memorable and reads faster than a log line, though it is a novelty. assumption: the user reads the morning page and would enjoy this.
  Done when: each stuck lane adds one verse of four lines or fewer to the morning page, and the verse names the lane's task id.

Empty cells: web Board × other agents × unsafe (agents don't write to the Board, so no unsafe path is shown); site/genesis × builders × any (builders don't touch the public page); phone or watch × unattended × any (the pack names no such surface beyond the read-only twin already listed, so I left it for the next brainstorm to name).

Next question: Which of the user's own sessions show the Board being opened, and from which device, since that decides whether the first-paint and grid ideas are worth building?
Next question: What does the user do in the first minute after a pile-up alarm, and which of those steps could a lane do for them?
