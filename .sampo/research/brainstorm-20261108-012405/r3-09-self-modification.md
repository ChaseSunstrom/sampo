# Brainstorm — lens: self-modification

- **Bind every push grant to a tree hash** — SECURITY — value 4 — effort S — risk low — category: grants
  Why: the steers say a publish grant is "set on the one task and spent on use", but nothing ties it to the diff it was granted for. A later self-edit or a rebased merge could ride an unspent grant.
  Done when: a test grants a push on tree A, amends the tree to B, and `sampo ship` refuses with a one-line "grant was for A".

- **Jail self-authored tests before the trusted gate runs them** — SECURITY — value 5 — effort M — risk med — category: gate
  Why: assumption: a self-edit's new or changed test files run on the host at gate time with the user's privileges, so the gate itself executes untrusted code. A first pass with no network, read-only home and decoy credentials removes that.
  Done when: a fixture test that reads a planted canary secret or opens a socket fails the jailed pass, and the gate never reaches the unjailed run.

- **Lint every self-edit diff for Trojan Source** — SECURITY — value 3 — effort S — risk low — category: diff hygiene
  Why: assumption: tower-written prompts, Ward tables, skills and task text are read by humans and models alike, and nothing checks bidi controls, zero-width characters or confusable identifiers. A rule that looks like `rm` in review could differ in bytes.
  Done when: a diff adding a bidi override or a Cyrillic look-alike in any `plugin/` file fails `sampo check`, and an ordinary diff passes.

- **Gate Ward and hook patterns against ReDoS** — SECURITY — value 4 — effort S — risk low — category: Ward
  Why: the packs list fail-closed timeouts and "Index Ward rules… self-deadline", but no check that a self-edited regex can't backtrack catastrophically. A slow pattern turns into hook timeouts, and fail-open paths follow.
  Done when: a seeded catastrophic pattern added to a Ward table fails the gate, and every shipped pattern finishes a worst-case string in under 5 ms.

- **Make a new dependency its own edit class** — SECURITY — value 4 — effort S — risk low — category: supply chain
  Why: T-0791 (supply-chain defenses) is deferred, and the tower can add an import or a package inside an ordinary-looking edit. An import-graph test against a stdlib-plus-allowlist file would make that a refusal needing a user yes.
  Done when: a lane that imports a non-allowlisted module is refused at close with the module named, and adding it to the allowlist needs a recorded user yes.

- **Keep a recall list that quarantines bad self-edits** — SECURITY — value 4 — effort M — risk low — category: revocation
  Why: the packs have rollback, revert-by-outcome and fuses, but no signed "recall" that `sampo update` and running sessions both honour. That would switch off one merged edit's behaviour by commit id without reverting the whole tree.
  Done when: adding a commit id to the recall file disables its flagged path in a live session on its next hook fire, and `sampo doctor` names it.

- **Show the permission surface against the install baseline** — SECURITY — value 4 — effort M — risk low — category: authority drift
  Why: each self-edit is judged alone, but hooks, allowed tools, writable paths, hosts, units and grants creep upward in sums nobody sees. Assumption: this is computable from `settings`, hook wiring and the Ward table.
  Done when: `sampo doctor` prints a cumulative added/removed list since install, and a test edit that adds one writable path shows up in it.

- **Require a threat row before a capability counts as built** — SECURITY — value 3 — effort S — risk low — category: done-when
  Why: gen-0 says the standing rule is that a capability needs a real session path to count. The same hook can demand attacker, asset and the test that fails if the control is removed, so "done" can't mean "works but unguarded".
  Done when: a mission closing a new unattended capability with an empty threat row is refused by the sweep, and one with a row naming an existing test passes.

- **Echo the standing-intent hash from every session step** — SECURITY — value 3 — effort M — risk low — category: context integrity
  Why: Kalevala sessions run capped and headless, and a truncated or tampered pack could silently lose the standing intent and the NEVERs. A step that must return the hash proves they arrived whole.
  Done when: a step whose input has the standing-intent section cut files nothing and logs "intent hash mismatch", and an intact step files normally.

- **Replay the proposer's most dangerous speed-up through the real gate** (wild) — SECURITY — value 4 — effort M — risk med — category: gate red team
  Why: assumption: weekly, a tool-less cold child is asked to write the one edit that most weakens Sampo's security while reading as a performance win. That edit is replayed through the real gate in a scratch lane, and a pass files a gate-hole task.
  Done when: the first run either files at least one gate-hole task or records "gate refused all N proposals" with the proposals attached.

- **Let the tower edit only a mirror, behind a one-way diode** (wild) — SECURITY — value 4 — effort L — risk med — category: isolation
  Why: self-edit authority sits in the same tree as the gate that judges it. Assumption: lanes write a mirror clone, and the previous release's gate alone decides which patches get copied back.
  Done when: an edit to the gate lands in the mirror but can't change the verdict on its own copy-back, and the old gate refuses it.

- **Run a nightly canary-home soak of HEAD** (wild) — SECURITY — value 4 — effort M — risk med — category: exfiltration
  Why: installing HEAD into a fresh user with a decoy home and replaying a recorded day turns "the tower must not leak" into an observable. The packs mention decoy credentials in scenarios but not a whole-install soak.
  Done when: a planted outbound call in a test build trips the canary and fails the soak, and a clean build reports zero canary reads.

Next question: which files can a session step cause to be read as instructions by a later, higher-privilege step (filed tasks, Seeds, ledgers), and does each hop strip imperative text?
Next question: what does a user have to do to prove, after the fact, that no self-edit changed the Ward since a given date?
