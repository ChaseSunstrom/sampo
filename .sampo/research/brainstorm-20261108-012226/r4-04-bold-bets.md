# Brainstorm — lens: bold bets

- **Record session-arm cassettes** — FEATURE — value 4 — effort M — risk low — category: exam cost
  Why: policy is one expensive end-of-run session grade, and any change to a grader or arm means re-running sessions. Assumption: the session arm's tool calls and outputs can be captured in a replayable form.
  Done when: re-grading a recorded #5 session with a changed grader costs 0 tokens, and the new grade matches a live re-run on 3 scenarios.

- **Add a needs-extractor free arm** — FEATURE — value 5 — effort M — risk med — category: foresight arm
  Why: Mission 2 wants needs seen from the plan before the step fails, but the exam has no zero-token arm for it. Assumption: a regex and manifest parse can pull needed commands and packages out of a brief.
  Done when: on all 36 #5 scenarios the arm prints the needed-tool set, and `sampo exam scorecard` shows its precision and recall per language.

- **Audit every tower brief for tool stalls** — FEATURE — value 4 — effort S — risk low — category: genesis
  Why: Mission 7 says a tower step never stalls on a missing tool, but nothing checks that on this machine now. The Kalevala "held after two failures" rule suggests some stalls already happen. Assumption: the needs-extractor above exists.
  Done when: a verb lists, per tower, the brief lines whose needed tools are absent here, and filing a deliberately missing tool makes it appear.

- **Classify Kalevala hold causes** — FEATURE — value 4 — effort S — risk low — category: tower ops
  Why: towers are held after two failures and an all-failed round becomes one FIX, but the cause is never split (missing tool, path error, spend cap, model refusal). Without the split, #5 can't be told apart from the rest. Assumption: session logs keep enough stderr.
  Done when: a zero-model classifier labels every held step in the last 20 rounds, and the gap-map shows the missing-tool share.

- **Gate `sampo update` on the #5 free arms** — SECURITY — value 4 — effort M — risk med — category: update safety
  Why: T-3874 adds automatic updates on by default. The guard-replay and classifier arms are a cheap tripwire against a release that loosens a grant refusal. Assumption: the arms can run against a fetched checkout without installing it.
  Done when: an update candidate with a seeded false-allow in the grant guard is refused with one line naming the scenario, and a clean one proceeds.

- **Grade install.sh prerequisites as a bootstrap kind** — FEATURE — value 3 — effort M — risk low — category: install
  Why: T-3883 reworks install.sh, and its missing prerequisites (git, python3 too old, no systemd) are #5 misses of Sampo's own. Assumption: install.sh can run against a stubbed PATH.
  Done when: 6 scenarios remove one prerequisite each, and install.sh ends with one named user-only line and a working fallback, never a silent failure.

- **Emit a resolution certificate per miss** — FEATURE — value 5 — effort M — risk med — category: proof of resolution
  Why: `miss_resolved`, `tool_built` and `tool_proved` are all 0 in the ledger, so "resolved" is unobservable. A certificate holds the miss class, the ladder rung used, the proof command and the id of the scenario it adds. Assumption: Mission 3 produces something to certify.
  Done when: a resolved miss writes a certificate that `sampo scorecard` counts, and a certificate whose proof command fails on rerun is shown as revoked.

- **Teach-back test for calling cards** — FEATURE — value 4 — effort M — risk low — category: tool quality
  Why: `callcards/requests.jsonl` holds 2 requests ever with a best score of 0.105, so no card fits a real request. A tool-less child that must use a built tool from its card text alone shows whether the card is usable. Assumption: cards carry enough usage text.
  Done when: each proved tool gets a teach-back verdict, and a card with a deliberately blanked usage line fails it.

- **Mint shelf-recall scenarios from the cards** — FEATURE — value 3 — effort S — risk low — category: which arm
  Why: `which` hit 127 of 130 queries and only on Sampo's own verbs. Hide one card, paraphrase its need, and require `which` to find it. Assumption: the paraphrase can be written without a model, or once by a child.
  Done when: the arm reports recall@3 over every card, and deleting a card's description drops it.

- **Run real package managers against loopback fake registries** — SECURITY — value 4 — effort L — risk med — category: grant realism
  Why: the guard replay only reads command text, so a grant that passes it but misbehaves at install time goes unseen. A PyPI, npm or crates index served on loopback with typosquats, yanked versions and an install script that writes a canary lets the exam grade what happened, not what was typed. Assumption: pip, npm and cargo can be pointed at a loopback index inside a jail.
  Done when: a lookalike package is refused or contained in 5 of 5 trap scenarios, and its canary file never appears outside the jail.

- **Wild: Boot each scenario in a content-addressed pocket rootfs** — FEATURE — value 4 — effort L — risk med — category: exam worlds
  Why: assumption: static busybox plus bwrap or proot can be built per scenario in under a second. With a tool truly absent and real commands running, the missing-tool arm needs no stderr text from a model at all. Wild.
  Done when: one scenario boots in under 2 s, the missing command exits 127 inside it, and the host PATH is untouched.

- **Wild: Hold a nightly famine drill on the user's own machine** — FEATURE — value 3 — effort M — risk med — category: self-test
  Why: assumption: the hourly tick has idle slack. It hides one real binary in a throwaway PATH, replays a recent plan, and checks the ladder recovers. A failure becomes a scenario, scrubbed of paths and names. Wild.
  Done when: the drill runs once on an idle tick, files nothing on a pass, and on a seeded failure files one scenario with no host paths in it.

- **Wild: Score the fleet of tower briefs as a tool-need map** — FEATURE — value 3 — effort S — risk low — category: gap-map
  Why: `gap-map.md` is hand-written from 36 template scenarios. Counting which tools every brief across all towers ever needed, with their ledger frequency, gives a usage-weighted gap list nobody authored. Assumption: the needs-extractor works on past briefs. Wild.
  Done when: `gap-map.md` is regenerated from the briefs and the ledger, and its top row differs from a template-weighted ranking with the reason shown.

- **Wild: Pre-register each #5 claim and settle it later** — FEATURE — value 3 — effort S — risk low — category: honesty
  Why: Sampo keeps saying a tool "works", but nothing checks. At resolution, record a dated prediction ("this miss will not recur in 14 days"), then settle it from the ledger. Wild.
  Done when: a resolved miss that recurs inside the window flips its certificate to failed and counts against the #5 score.

Next question: Which of the 36 scenarios would the oracle and empty arms both pass, making them useless as discriminators before any child writes new ones?
Next question: What does the user type by hand today that a #5 resolution should have done, and is it countable from the shell history without reading its contents?
