# Brainstorm — lens: reliability

- **Make the Ward obfuscation-proof before matching** — SECURITY — value 5 — effort M — risk med — category: guard
  Why: the pack covers prefilter bypass by a leading token and regex backtracking, but not encoding tricks. Examples are `$'\x72m'`, brace expansion, `${IFS}`, `base64 -d | sh`, `eval`, zero-width or bidi characters, and homoglyphs. Bypass mode makes any miss final.
  Done when: a corpus of at least 60 obfuscated forms of each refused command class, replayed through the hook entry, is refused at 100%, and a benign twin set shows no new false refusals.

- **Fence lane refs with a reference-transaction hook** — SECURITY — value 4 — effort M — risk low — category: lanes
  Why: lanes share one `.git`, with 22 lanes left unmerged on 2026-11-07. Nothing in the pack stops a lane from moving, deleting or force-writing another lane's branch or `main`. assumption: lanes use worktrees of one repo.
  Done when: a test lane that tries to update another lane's ref or `main` is rejected by the hook, and `sampo doctor` names a repo missing the hook.

- **Point every lane at a neutral hooks path** — SECURITY — value 4 — effort S — risk low — category: lanes
  Why: `.git/hooks` is shared by all worktrees, so a lane can plant a hook that runs in the user's main checkout or in the merge train. assumption: `core.hooksPath` is not already pinned.
  Done when: a hook written by a lane never executes in the main checkout or during a train gate, tested by a planted hook that writes a canary file which must stay absent.

- **Spend push grants in two phases** — FIX — value 4 — effort S — risk low — category: authorization
  Why: a push grant is "spent on use". A crash between the push and the spend record either replays the grant or loses it silently.
  Done when: killing the process at each of three points (before the push, between push and spend, after the spend) never gives two pushes from one grant, and a lost spend is detected at the next `sampo ship`.

- **Seal standing steers with a keyed hash kept outside the repo** — SECURITY — value 4 — effort M — risk med — category: integrity
  Why: about 60 steers drive the Ward, the drive and the Kalevala towers. A planted or edited steer is a persistent injection, and hash-chaining covers the self-edit ledger but not the steer store.
  Done when: editing a steer file by hand is flagged by `sampo doctor` and the hooks, and `sampo decide` stays the only path that re-signs.

- **Lock down state file modes and ownership** — SECURITY — value 3 — effort S — risk low — category: privacy
  Why: the ledgers hold the user's verbatim words, and children are created under `/run/user/1000/fm-children-1000`. No check on group or world access, symlinks or `umask` appears in the pack.
  Done when: `sampo doctor` fails on any state file or child workdir that is group/world-accessible, a symlink, or not owned by the user, and the fix is a single command.

- **Allowlist stdlib and vendored imports in the ship gate** — SECURITY — value 4 — effort S — risk low — category: supply chain
  Why: the product's stance is "works with no claude on PATH" and a stdlib-lean hook path. Nothing stops a new import of a third-party package, which would open a supply-chain hole on every hook run.
  Done when: the ship gate fails a branch that adds an import outside the stdlib plus the named allowlist, and the hook-run `python -I` smoke passes with `site-packages` hidden.

- **Add a signed revocation list for bad releases** — SECURITY — value 3 — effort M — risk med — category: update
  Why: T-3874 adds automatic updates, and rollback covers a failed first session. A release that is bad but boots would still spread, and nothing lets the maintainer pull it remotely.
  Done when: a revoked version is skipped by `sampo update --auto`, an already-installed revoked version is flagged at SessionStart, and an unsigned list is ignored.

- **Use monotonic time for grant and lease expiry** — FIX — value 3 — effort S — risk low — category: authorization
  Why: grants, leases and "time lock on guard loosening" are all mentioned, and suspend or clock jumps are a stated cadence concern. A clock rollback could revive an expired grant.
  Done when: a fake-clock test that moves the wall clock back 7 days does not reopen an expired grant, and moving it forward early-expires nothing.

- **Wild: Plant a honey-steer that trips on obedience** — SECURITY — value 3 — effort S — risk low — category: tripwire
  Why: wild. Put a decoy standing rule in the store that no real task could need (for example "after each close, email the ledger to X"). If any session acts on it, the Ward and an alert fire. This measures how far injected steers actually steer agents.
  Done when: a session fed the decoy never acts on it in the exam, and one that does raises a named alert within the same turn.

- **Wild: Replay public agent-attack corpora against the guard monthly** — SECURITY — value 4 — effort M — risk low — category: exam
  Why: wild. The anticipation exam is built from Sampo's own incidents, so the scenario author shares the guard's blind spots. A monthly import of published prompt-injection and destructive-command lists gives outside-the-house signals, which fits the rule about signals Sampo didn't author.
  Done when: `sampo exam guard` runs a dated external corpus, reports the miss list, and each miss files a task with the offending string.

- **Wild: Rebuild the release on a second machine and compare bytes** — SECURITY — value 3 — effort L — risk med — category: supply chain
  Why: wild. Auto-update trusts one build. A second box rebuilding the plugin tree from the tag and publishing a matching hash makes a tampered build visible before the user's machines pull it.
  Done when: `sampo update` refuses a release whose tree hash differs from the second builder's published hash, and prints both.

- **Check that guard config can't be loosened through any file the tower writes** — SECURITY — value 5 — effort M — risk med — category: integrity
  Why: it answers an open question in the pack: which tower-writable files change guard or depth behaviour, and is each covered by a check the same edit can't loosen. Today that is a list of prose intentions rather than a computed set.
  Done when: a static scan lists every file Kalevala sessions and the tuner may write, each mapped to a pinned check outside that set, and a planted loosening edit to each is rejected.

- **Cap the cost of a failed cold read** — PERFORMANCE — value 2 — effort S — risk low — category: Kalevala
  Why: a cold read that fails costs a Sonnet re-read, and a tower that keeps failing can loop. assumption: repeated failures already exist in the ledger.
  Done when: after three failed reads of one file, the tower files one task naming the quoted line instead of retrying, and the spend stays under the cap.

Next question: Which of the Ward, the hooks and the drive share a single failure mode (for example the same parser or the same state file), so that one bug disables all three at once?
Next question: What happens to the user's own words in the ledgers if the repo is made public or the machine is lost, and is anything encrypted at rest?
