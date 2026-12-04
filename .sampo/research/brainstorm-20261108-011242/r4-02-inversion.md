# Brainstorm — lens: inversion

- **Ban "too ambitious" as a kill reason** — FEATURE — value 4 — effort S — risk low — category: kill ledger
  Why: The standing rule says no idea is killed for ambition. Only proven harm, exact duplication, or a failed spike with a recorded blocker (sent to not-yet.md) may remove one. Nothing stops a rejected approach from citing "too large". Assumption: kill reasons are free text today.
  Done when: a rejected approach whose kill reason is only size, effort or risk-of-ambition fails the Approach lint, and one citing a harm, a duplicate, or a blocker with a probe passes.

- **Keep Sampo's own notes out of the "use what exists" probe** — FIX — value 4 — effort S — risk low — category: probe integrity
  Why: The map shows `.sampo/research` (2836 files) and `.sampo/tasks` (2418) as the largest folders, and these mention almost every idea. A grep for an existing feature can hit a note about the idea and report "exists". Assumption: the probe greps the whole tree.
  Done when: an "exists" scenario with a decoy note describing the feature as an idea (and no code) makes the probe answer "not built", and a real implementation still answers "exists".

- **Add a unanimity alarm** — FEATURE — value 4 — effort M — risk med — category: blind spots
  Why: Existing ideas escalate depth when cheap readings disagree. The inverse is unaddressed: on an L task, if every reading, child and lane agrees at once, that suggests a shared blind spot. Assumption: children are often the same model family.
  Done when: on an L task where all candidates are identical, a contrarian child on a different model is spawned, and a planted shared-blind-spot scenario is caught by it.

- **Cap depth by brief trust before reading it** — SECURITY — value 4 — effort S — risk low — category: wallet defence
  Why: A hostile issue or CI text can phrase a brief to push the tier up and burn the spend cap on thinking, including in unattended Kalevala steps. Assumption: tier is partly derived from the brief's words.
  Done when: an untrusted-origin brief stuffed with "critical, all angles, security" stays under a fixed token ceiling, and the ceiling is set from the source, not from the text.

- **Prompt-exemplar audit for ritual lists** — FIX — value 3 — effort S — risk low — category: ritual thinking
  Why: Approach sections that all read alike probably copy the sample phrasing in the templates and prompts. Fixing the lint without fixing the exemplar leaves the cause. Assumption: templates carry sample Approach text.
  Done when: the thinking templates contain no sample Approach sentences, and the repeated-phrase rate across the next 20 tasks drops below a set ceiling.

- **Put a ceiling on the sum of mandatory thinking steps per tier** — CLEAN — value 4 — effort M — risk low — category: gate stacking
  Why: Many proposed steps (falsifier, probes, crossbreed, ledger, receipt) are each reasonable. Together they can make an S task pay an L task's cost. Assumption: each step is added separately and nobody sums them.
  Done when: the ship gate sums the steps required for tier S and fails if the count exceeds the budget, and adding a step requires removing one.

- **Skip scaffolding the host's own thinking already covered** — PERFORMANCE — value 3 — effort M — risk med — category: double thinking
  Why: Newer models reason natively, so a scaffold that lists readings again pays twice. Assumption: the transcript exposes the host's thinking blocks or a proxy for them.
  Done when: on tasks where the host's own thinking enumerated at least as many readings as the scaffold requires, the scaffold is skipped, and the exam's recall and tokens-per-result do not get worse.

- **Rule out infeasible alternatives at listing time** — FIX — value 3 — effort S — risk low — category: fake alternatives
  Why: Another kind of fake alternative is an approach that needs something the box lacks (no GPU, a blocked permission, a tool that is not installed, a model not pulled). Open work shows blocked items such as T-0325 and T-0335. Assumption: feasibility is not checked when approaches are listed.
  Done when: an approach needing an absent binary or an unauthorised action is listed as "infeasible: <named blocker>" with a probe, and is not offered as a live option.

- **Invalidate in-flight thinking when a steer changes** — FEATURE — value 4 — effort M — risk med — category: stale decisions
  Why: There are over 50 standing steers, and new ones arrive mid-run. A decision tree built before a steer can contradict it and get shipped. Assumption: trees are kept per task and not tagged with the steer set.
  Done when: recording a steer marks open task trees whose chosen approach conflicts with it, and a planted scenario with a mid-task steer re-plans before closing.

- **Retire receipt lines the user never acts on** — CLEAN — value 3 — effort S — risk low — category: attention cost
  Why: Several proposed outputs (depth receipt, stop reason, changed-mind line, loser in the receipt) each add text for the user to read. Assumption: nothing measures whether any of them changes what the user does next.
  Done when: each receipt line has a logged downstream-action rate, and a line with no effect over 30 closes is removed automatically with its reason recorded.

- **Start the reversible first edit while thinking continues** — PERFORMANCE — value 3 — effort M — risk med — category: time to first edit
  Why: Exhaustive thinking delays the first visible action, and the user feels that wait even when depth is justified. Assumption: no time-to-first-edit measure exists per tier.
  Done when: time-to-first-edit is logged per tier, and a tier-M task starts a scratch edit within a set time and discards it if the choice changes.

- **Check reviewers for rubber-stamping the Approach section** — FEATURE — value 3 — effort S — risk low — category: reviewer attention
  Why: Cold reviewers can pass long Approach sections without reading them, which makes depth look valuable. Assumption: reviews are not scored on citing the section.
  Done when: a review that passes a planted wrong Approach claim without quoting it counts as a miss, and the citation rate per reviewer model is reported.

- **Wild: flag confidence that rises without evidence** — FEATURE — value 3 — effort M — risk med — category: rationalisation signature
  Why: Wild. A thinking pass whose stated confidence climbs while no probe ran and no new reading was added is probably justifying the first instinct. It can be detected with no model call. Assumption: confidence is stated per pass.
  Done when: a recorded trace with rising confidence and zero new evidence is flagged, and a trace with confidence tied to probe results is not.

- **Wild: link each diff hunk to the reading behind it** — FEATURE — value 3 — effort L — risk med — category: provenance
  Why: Wild. A hunk with no chosen reading is "unthought" and gets a cheap falsifier before close. This catches work the plan never covered, which is different from a plan written to fit the diff.
  Done when: a diff hunk unrelated to any listed approach is flagged at close, and every hunk in a well-planned task maps to a reading.

- **Wild: rotate three Approach templates and see whether structure matters** — FEATURE — value 2 — effort M — risk low — category: ritual test
  Why: Wild. If outcomes and reopen rates do not differ across structurally different templates, the structure is decoration and can be simplified.
  Done when: over a set number of tasks the three templates have a measured difference in reopen rate, or the section is reduced to the cheapest one.

Next question: How often does a reopened or hand-fixed task trace back to a thinking step the agent ran but whose result it ignored, rather than a step it skipped?
Next question: Does exhaustive thinking in a Kalevala step with no user present change what gets filed, or only what gets written about it?
