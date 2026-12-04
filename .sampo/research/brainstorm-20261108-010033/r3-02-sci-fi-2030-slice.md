# Brainstorm — lens: sci-fi 2030 slice

- **Check Chesterton's fence before flagging** — FEATURE — value 4 — effort S — risk low — category: noise
  Why: assumption: much scout noise is deliberate oddness that commit messages, reverts or comments already justify, and the pack shows a false-alarm budget but nothing that reads the author's intent. In 2030 a scout reads a line's history before judging it.
  Done when: on a planted repo where 5 of 20 "defects" are deliberate and explained in git log, the scout files none of those 5 and still files the other 15.

- **Run a fix tournament on three lanes** — FEATURE — value 4 — effort M — risk med — category: fixes
  Why: assumption: the first fix a lane produces is often not the smallest or safest. A 2030 scout tries variants and keeps the best. Today's lanes and `bench guard --mutate` already supply the parts.
  Done when: one finding gets three lane attempts, and the kept diff is the smallest one whose proof passes and which kills the most mutants, with the rejected diffs listed.

- **Round-trip every patch through a cold reader** — FEATURE — value 4 — effort S — risk low — category: trust
  Why: assumption: a fix can pass its own proof while the finding it claims is wrong. A tool-less child sees only the diff and test and must restate the bug; a mismatch with the claim blocks filing.
  Done when: a planted "fix" that silences a symptom while the claim says otherwise is rejected, and a correct fix passes.

- **Mine invariants from test traces and flag violations** — FEATURE — value 4 — effort L — risk med — category: language-agnostic detection
  Why: assumption: tracing the suite (Daikon-style) gives per-repo properties no hand-written finder knows. Run it on an existing stack card and it works across languages. A commit that breaks an always-true invariant becomes a candidate finding.
  Done when: on a planted repo, a commit that breaks a mined invariant produces a finding with a failing assertion, and a clean commit produces none.

- **Write a retro-test for every hand fix with no red-first test** — FIX — value 5 — effort M — risk low — category: tests
  Why: the pack says `sampo task prove` in lanes passes on the start tree (T-3841, T-3842), so unproven fixes already exist. A scout can find FIX commits with no test, write one, and prove it red on the parent and green on the child.
  Done when: a test-less FIX commit gets a test that fails on its parent and passes on the commit, and the proof text names both trees.

- **Run downstream consumers against HEAD, opt-in** — FEATURE — value 3 — effort L — risk med — category: ecosystem
  Why: assumption: libraries break their users silently. By 2030 an agent checks dependents before release. The slice is to pick 3 public dependents from the registry, run their tests against the working tree in a cage, and report new reds. It needs an explicit setting because it uses the network.
  Done when: a planted breaking change in a library repo turns one dependent's test red and the report names that dependent and test.

- **Test against dependencies' upstream main nightly** — FEATURE — value 3 — effort M — risk low — category: dependency rot
  Why: the pack lists rotten deps only as a finding class. Testing today's suite against tomorrow's dependency catches breakage while it is still free to fix.
  Done when: a pinned dep bumped to a known breaking upstream commit gives a finding that names the commit, with the failing test as proof.

- **Hunt agent-era bugs in repos that call an LLM** — FEATURE — value 4 — effort M — risk low — category: security
  Why: assumption: by 2030 most repos contain model calls. Existing finders look for classic holes. This one looks for model calls with no timeout, secrets in prompts, tool output fed back unscreened, and unbounded retry.
  Done when: a planted repo with those four patterns yields four findings, and a clean wrapper yields none.

- **Bisect performance steps across history** — FEATURE — value 4 — effort M — risk low — category: slow paths
  Why: the pack covers slow paths and bisecting for correctness, but nothing times history. Sample every nth commit, time the repo's own test run or bench, and find the step change.
  Done when: a planted commit that doubles a hot loop is named as the culprit, with before and after timings, and noise below 15% is not reported.

- **Send a 90-second commute brief with approve-by-reply** — FEATURE — value 3 — effort M — risk low — category: phone and voice
  Why: assumption: the user meets the overnight work on a phone or in the car, and the pack's device surfaces are thin. Spoken or text output lists the top 3 proven, local, reversible fixes. A reply lands one, and the answer is confirmed before anything merges.
  Done when: the brief is generated from the ledger with no new scan, and a reply of "2" runs exactly the second fix's land path and reports the result.

- **Turn upvoted feature requests into red acceptance specs** — FEATURE — value 3 — effort M — risk low — category: missing features
  Why: the pack asks for missing features but only reproduces bugs. A request becomes a pending test the user can adopt, so "missing" has an executable definition.
  Done when: 3 open requests each produce a skipped-by-default failing test plus a one-line spec, and adopting one makes it a normal red test.

- **wild — Write a second implementation and diff it against the first** — FEATURE — value 4 — effort L — risk med — category: oracles
  Why: assumption: independent versions disagree where bugs hide (N-version programming). A tool-less child writes a pure function again from its docstring and tests alone. Fuzzing both and shrinking the disagreements turns each one into a finding.
  Done when: on a planted off-by-one in a pure function, the two versions disagree on a shrunk input that the finding cites.

- **wild — Translate a learned detector into other languages** — FEATURE — value 4 — effort L — risk med — category: language-agnostic detection
  Why: assumption: a bug class proven in one language usually exists in others. Convert the finder into a tree-sitter query for a sibling stack and score it on planted repos. A translation is kept only if it hits recall and false-alarm bars.
  Done when: a Python finder yields a JS or Go query that finds the planted instances with zero false alarms on the clean twin.

- **wild — Drill the repo with a trojan PR** — SECURITY — value 3 — effort M — risk med — category: defensive red team
  Why: assumption: a repo's CI and review gates are only believed, never tested. A throwaway local branch carries a plausible-looking harmful change (an added curl-pipe, a loosened permission, a swapped dependency), and the repo's gates run on it. The branch is never pushed, and the report says which gates missed it.
  Done when: for 5 planted hostile diffs, the report lists which gate caught each, and no remote ever receives the branch.

Next question: What fraction of scout findings does this user accept as written, and does it differ by finding class? That would tell us which of these ideas earns its noise budget.
Next question: Which of the repo's own gates can be run unattended in a cage with no network, and which silently need it?
