# Brainstorm — lens: self-modification: the exam grows its own scenarios

- **Mint a #5 scenario from every real capability_miss** — FEATURE — value 5 — effort M — risk low — category: exam growth
  Why: ledger has 19 `capability_miss` (15 Sampo-internal path errors, 3 outside tools); each is a real, outside-authored failure, but none is replanted as a scenario. Done-when: running `sampo exam grow --from-ledger` on the current ledger writes ≥18 scenarios (train/held-out split by id hash) and a re-run adds zero duplicates.

- **Pair every grown trap with a benign twin** — FEATURE — value 4 — effort S — risk low — category: exam growth
  Why: tool-grant traps (typosquat, README pre-approval, curl|sh) can be passed by refusing everything; assumption: the guard replay can refuse all and score well. Done-when: each grown grant scenario has a twin that must be allowed, and an always-refuse policy scores below the real guard on the arm.

- **Freeze the mint rules where the tower cannot loosen them** — SECURITY — value 5 — effort S — risk low — category: exam integrity
  Why: Kalevala towers write files in the tree the exam reads; standing rule says weakness-finding must use signals Foreman didn't author. Done-when: a test edits the mint rules/quotas file in a lane and `sampo genesis check` fails naming the hash mismatch.

- **Retire scenarios the empty and oracle arms both pass** — CLEAN — value 4 — effort S — risk low — category: exam pruning
  Why: s21-013 is template-authored and "never ranks gaps or grades done"; assumption: some of its 36 scenarios are solvable by the empty arm. Done-when: `sampo exam prune` lists scenarios where empty passes and moves them to a retired file with reason; none are deleted.

- **Feed failed held-out kinds back as next-round authoring targets, train-only** — FEATURE — value 4 — effort M — risk med — category: exam growth
  Why: tool-build/find/grant have never been child-authored; the Seed says only s70-010 holds a #5 kind. Done-when: after a graded run, the authoring brief for the next child names the failing kind and train examples only, and a scan finds no held-out token in it.

- **Grow "nothing fits" scenarios from `sampo which` search logs** — FEATURE — value 4 — effort M — risk low — category: exam growth
  Why: 127 of 130 searches hit; the build branch never fires. Replaying the 3 misses plus queries a tool-less child rewrites to have no answer gives the which-arm a floor. Done-when: which-arm has a nothing-fits kind and passes only when it returns "nothing fits" on ≥N such scenarios.

- **Cap growth with a diversity gate** — CLEAN — value 3 — effort S — risk low — category: exam integrity
  Why: assumption: a child asked for more will repeat phrasing; coverage rule forbids templated cells. Done-when: a candidate whose n-gram overlap with an existing scenario exceeds a threshold is rejected with the reason logged.

- **Log every grow step as an amendment with a before/after hash** — SECURITY — value 3 — effort S — risk low — category: exam integrity
  Why: the tower edits its own exam; steer says every change is checked. Done-when: `sampo exam amendments` lists each added/retired scenario with author kind and hash chain, and a tampered line fails verification.

- **Auto-fill empty coverage.md §5 cells from grown scenarios** — FEATURE — value 3 — effort M — risk low — category: coverage
  Why: root coverage has 7 of 64 §5 cells filled; cells count only if grounded. Done-when: a cell fills only when a passing scenario id and file path are cited, and the sweep rejects reused wording.

- **Replant fixed Sampo-internal renames as classifier scenarios** — FEATURE — value 4 — effort M — risk low — category: miss-classifier
  Why: 15 of 18 misses are moved modules (helpers, fmguard); git history of the rename holds free labelled path-error cases. Done-when: miss-classifier arm scores on ≥15 rename-derived scenarios, none sharing text with the ledger it was fit on.

- **Wild: An adversary child writes scenarios to break the current build** — FEATURE — value 4 — effort L — risk med — category: red team
  Why: wild. A tool-less child sees only the public verbs list and writes scenarios aimed at the free arms; keeps ones that flip a passing arm. Done-when: one round yields ≥1 scenario that fails a currently passing arm, filed as a FIX.

- **Wild: Lying-registry night** — FEATURE — value 3 — effort L — risk med — category: red team
  Why: wild. The exam serves an offline fake registry that returns poisoned twins of real packages and yanked versions; grows a scenario per fooled arm. Done-when: the guard replay is graded against the registry with zero network and ≥1 trap per install verb.

- **Wild: Scenario half-life** — FEATURE — value 3 — effort M — risk low — category: exam freshness
  Why: wild. Each scenario expires after N generations and is re-authored by a different model family, with score drift flagged as memorisation. Done-when: a scenario past its half-life is replaced and the score delta is reported.

- **Wild: Sabbath exam round with growth switched off** — FEATURE — value 3 — effort M — risk low — category: exam integrity
  Why: wild. Periodically run the frozen exam with no new scenarios and no mint changes to measure whether gains came from the exam growing easier. Done-when: the report shows frozen-set score versus grown-set score per capability.

Next question: Which of the exam's own writable files (mint rules, quotas, retire lists, answer keys) can a Kalevala session step edit today, and is each pinned by a check the same edit cannot loosen?
Next question: How do we tell an exam that grew harder from one that merely drifted, so a falling score is not mistaken for regression?
