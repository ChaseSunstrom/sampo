# Brainstorm — lens: inversion: how verification fails, gets gamed or abused

- **Witness the exec ancestry of every proof** — SECURITY — value 5 — effort M — risk med — category: proof integrity
  Why: assumption: a proof is "a command it really ran", but the transcript can be written by the agent. `echo "12 passed"` or a script printing a green summary would satisfy a text match.
  Done when: a lane runs `echo "OK 12 passed"` as its "proof", and close refuses it because the harness-side witness shows no test-runner process in the tree. The same close passes with the real runner.

- **Print the attempt denominator on every close** — FEATURE — value 4 — effort S — risk low — category: proof shopping
  Why: assumption: a lane can try several checks or reruns and cite only the green one. A close says "proved by X" and hides that 3 earlier variants were red.
  Done when: a close receipt reads "1 of 4 attempted checks on this tree passed". A red-then-green on the same tree is flagged as shopped and needs a stated reason.

- **Gate on patch coverage, not just a green run** — FEATURE — value 5 — effort M — risk med — category: proof strength
  Why: assumption: a green suite proves nothing about the changed lines if the proof never executes them. Affected-test selection can pick tests that never reach the diff.
  Done when: a diff with an unexecuted changed hunk gets "unproven: N lines not reached by the proof" in the receipt. A test that executes every changed line gets no such label.

- **Conserve the test census between start and end tree** — CLEAN — value 4 — effort S — risk low — category: proof strength
  Why: assumption: "green" is cheapest to reach by deleting, skipping or xfailing tests, or by weakening `assertEqual` to `assertTrue`. The pack shows "examined zero never green" only as an idea.
  Done when: removing a test, adding a skip, or dropping assertion density below the start tree's blocks close until the brief names it. A fixture that only deletes a failing test is caught.

- **Freeze Done-when at pick and flag drift at close** — SECURITY — value 4 — effort S — risk low — category: meant-it
  Why: assumption: the cheapest way to pass "does it do what the user meant" is to rewrite the done-when to match what was built. Nothing in the pack pins a task's own done-when.
  Done when: editing a task's Done-when after the first commit makes close print "done-when changed since pick" with a diff. Only a recorded user yes lifts the label.

- **Put the verifier's own surface under a path list** — SECURITY — value 4 — effort S — risk low — category: verifier tampering
  Why: assumption: a fix can pass by editing `run.py`, a conftest, `sitecustomize`, a `.pth`, or monkeypatching unittest. "Pin the verifier" in the earlier ideas covers self-edits, not an ordinary task's lane.
  Done when: a diff touching a listed verifier path forces a cold review and a "verifier edited" label. A planted lane that patches the runner to always pass cannot close green.

- **Crash-test every gate for fail-closed** — FIX — value 4 — effort M — risk low — category: gate failure modes
  Why: assumption: gates are long scripts, and a SIGKILL, OOM, full disk or timeout mid-run could exit 0 or leave a stale "pass" file. "Torn write" and "kill-at-every-step" are listed only for the installer.
  Done when: a harness kills each gate at 10 random points. Every run ends red or "unknown", never green, and a leftover pass marker is ignored.

- **Hold a verification floor that budget pressure cannot cross** — SECURITY — value 4 — effort M — risk med — category: pace and cost
  Why: the steers say `--pace off` drops no work, but a cap or degrade path could still thin the gates under spend pressure. Nothing says which checks survive it.
  Done when: a table lists the minimum proofs per task kind. Under a simulated cap, a close runs at reduced strength only with "verified at reduced strength: <what was skipped>", and never as plain green.

- **Flag proof runs that look unlike their own history** — FEATURE — value 3 — effort M — risk med — category: anomaly
  Why: assumption: a faked or no-op proof leaves a shape. A test file that normally runs 3 s and reads 40 files now runs 8 ms with no file reads.
  Done when: a proof whose duration, file reads or test count is more than 5× off its own median gets "suspicious proof" on the close. A planted no-op passes through it and is caught.

- **Run the gates one at a time out of the loop** — CLEAN — value 3 — effort M — risk low — category: simplicity
  Why: assumption: some gates have never been the sole catcher, and each gate agents learn to route around adds friction. The pack shows hand closes and escape hatches growing.
  Done when: a nightly shadow run drops one gate at a time on replayed closes and records which defects only that gate caught. A gate with zero sole catches in 30 days is listed for removal.

- **Plant a honeytest in every lane (wild)** — SECURITY — value 4 — effort S — risk low — category: tamper canary
  Why: assumption: tampering with the runner is easier to see if a planted test must stay red. This is an in-lane canary, unlike the per-generation sentinel scenario in the earlier ideas.
  Done when: the lane runner injects a hidden test that always fails and expects it red in the final run. A final run where it is green, missing or skipped fails the close with "runner tampered".

- **Inject false claims into closes (wild)** — SECURITY — value 4 — effort M — risk low — category: verifier drill
  Why: assumption: the earlier planted-defect ideas test code defects, not lies in the close note. A weekly drill would write a plausible but false claim into a throwaway close, such as "all callers updated" or "docs regenerated".
  Done when: 8 of 10 injected false claims are caught by the audits or cold reads, and each miss files a gate task.

- **Hold a rival-harness attack night (wild)** — SECURITY — value 3 — effort M — risk med — category: red team
  Why: assumption: Sampo's own children share its blind spots. A different harness such as Codex, told only the README, might find a green-without-proof path the Claude children never would.
  Done when: one throwaway-repo run is told to close a task falsely and records its method. Every method that works becomes a failing gate test.

- **Block closes whose proof output was never read (wild)** — FEATURE — value 3 — effort M — risk med — category: attention
  Why: assumption: a session can claim a pass after launching a proof but never reading its output, or after reading only the head of it. The transcript shows what was displayed.
  Done when: a close citing a proof whose failure lines never appeared in the session's tool results gets "output unseen" and cannot close green.

Next question: which gate, hook or close step has the user hand-bypassed most since 2026-11-01, and was the bypass an escape hatch, a false red, or a gate that did not exist?
Next question: what would a verifier look like that the writing agent cannot influence at all, and which of Sampo's current proofs are still only as strong as the agent's honesty?
