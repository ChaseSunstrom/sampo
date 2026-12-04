# Brainstorm — lens: foreseeing breakage

- **Forecast exploit chains across Sampo's own trust boundaries** — FEATURE — value 5 — effort L — risk med — category: security
  Why: the pack shows many separately-listed holes (repo-borne git execution, drafted skills, auto-update, Kalevala sessions reading credential paths, hostile issue text feeding triggers), but each is treated alone. Real breakage comes from chains: hostile repo text → drafted skill → auto-update or trigger → unattended write. Assumption: no tool currently walks the combined graph.
  Done when: `sampo anticipate chains` prints at least one ranked path from an untrusted input to an unattended write or egress, and a planted chain in a fixture repo is found.

- **Gate auto-update on a pre-fetch trust check, not only a post-fetch verify** — SECURITY — value 5 — effort M — risk med — category: update security
  Why: T-3874 makes updates automatic and on by default. The idea list covers signing and rings, but the failure to foresee is a compromised origin or force-pushed tip being applied before anyone sees it. Assumption: fetch currently trusts the origin's branch tip.
  Done when: a fixture origin with a rewritten history, or a tip not descended from the last installed commit, makes `sampo update --auto` refuse with a one-line reason and leave the tree untouched.

- **Alarm when a security control's own refusal count falls to zero over a quiet week** — FEATURE — value 4 — effort S — risk low — category: guard liveness
  Why: pack evidence of silent-zero risk (dead hooks, stale sessions on an old Ward, shim plugins registering duplicates). A guard that silently stopped firing looks identical to a calm week. Assumption: refusals are already logged per session.
  Done when: a fixture week with the Ward disabled but normal traffic raises a `guard-silent` line in `sampo doctor`, and a normal week does not.

- **Fuzz every secret-redaction path with the user's real token shapes** — SECURITY — value 4 — effort M — risk low — category: secret leakage
  Why: Kalevala children, verbatim steer capture, brainstorm packs (which ship the user's words to external models) and the live page all move user text. A missed redaction is irreversible once sent. Assumption: redaction is regex-based and tested on a small set.
  Done when: a corpus of 50+ planted secret shapes (including split, base64 and URL-encoded forms) is scrubbed from every outbound pack, ledger and page fixture, with a failing case reported by sink name.

- **Predict which lane or session can write outside its allowed footprint before it starts** — FEATURE — value 4 — effort M — risk med — category: containment
  Why: lanes, headless children and macros all gain write reach, and the pack lists a no-file-editing-tools rule for Kalevala sessions as a text-level promise. Assumption: footprints are declared in briefs but not checked against the tool set at launch.
  Done when: launching a session whose tool set can reach a path outside its declared footprint is refused at launch, with the offending path named.

- **Detect a weakened guard by diffing capability, not text, on every self-edit** — SECURITY — value 5 — effort M — risk med — category: self-edit safety
  Why: lean cuts, self-edits and the tower write hooks, caps and exam keys, and text diffs hide a loosened check inside a refactor. Assumption: the current gate compares test results, not what the Ward can still refuse.
  Done when: a self-edit that removes one refusal rule while all tests stay green is blocked by a refusal-corpus replay that shows the lost refusal.

- **Wild: Run a nightly "hostile maintainer" that pushes a trojan commit at the update channel** — FEATURE — value 4 — effort M — risk low — category: red team
  Why: the update, skill and trigger paths all consume remote text. A scripted adversary against a throwaway origin tests them end to end instead of one by one. wild
  Done when: the nightly run produces a report where every planted lure (bad tip, poisoned skill, hostile issue) is shown refused, or a task is filed for the one that was not.

- **Wild: Print a "blast radius if I am wrong" card for every unattended permission** — FEATURE — value 4 — effort M — risk low — category: consent
  Why: the standing yes covers broad unattended work; the user cannot foresee what it would cost if a trigger misfired. A concrete card per grant (files touchable, money spendable, network reachable) makes the unseen visible. wild
  Done when: `sampo grants` lists each active grant with computed reach, and changing a grant changes the card.

- **Wild: Keep a canary credential that nothing legitimate may ever read** — SECURITY — value 4 — effort S — risk low — category: tripwire
  Why: the pack asks about credential-path reads by headless children and egress, but only static denial is proposed. A fake token in the real home paths, with an alert on any read or outbound sighting, catches what the static lists missed. wild
  Done when: a session that reads the canary file or sends its string anywhere raises a doctor alert naming the session and sink.

- **Expire every standing permission by default and renew on use** — FEATURE — value 4 — effort M — risk low — category: grants
  Why: the push grant, core yes and trust steers are durable, and the pack's own rule says approval in one context should not extend to the next. Assumption: grants have no expiry today.
  Done when: a grant unused for its window lapses, `sampo doctor` names it, and an in-use grant renews silently.

- **Verify the exam's own security scenarios against the hostile paths that really exist** — FIX — value 3 — effort S — risk low — category: exam coverage
  Why: this task is the anticipation exam; the pack lists many hostile surfaces (issue text, CI logs, repo prose, compaction summaries) but no evidence the exam has one scenario per surface. Assumption: coverage is uneven.
  Done when: a surface-by-scenario table shows at least one planted scenario per untrusted-input surface, and any empty row is filed as a task.

- **Add a leak-check on `git push` for private words and paths** — SECURITY — value 4 — effort S — risk low — category: publishing
  Why: ship pushes to public GitHub on a standing grant and the README, site and exam data are generated from user-adjacent material. Assumption: the push gate runs tests but not a privacy scan.
  Done when: a commit containing a planted home path or steer text fails `sampo ship` with the file and line named.

Next question: Which of Sampo's trust boundaries have never had a hostile input put through them end to end, and what would the first one cost to build?
Next question: If the update channel, the skill drafter and the trigger table were all compromised on the same night, what would the user see the next morning?
