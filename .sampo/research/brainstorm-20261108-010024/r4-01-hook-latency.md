# Brainstorm — lens: hook latency

- **Drive headless sessions through the Agent SDK with in-process hook callbacks** — PERFORMANCE — value 4 — effort L — risk med — category: hooks/headless
  Why: Kalevala sessions, lanes and `sampo smith` children are headless, and each tool call spawns a hook process, even though the SDK can run the Ward and context hooks as callbacks inside the driving process (wild; assumption: Sampo can adopt the SDK for those children).
  Done when: a Kalevala session's trace shows 0 hook `execve`s and the same refusal corpus passes in both modes.

- **Index Ward rules by a required literal, compile them lazily, and self-deadline** — SECURITY — value 5 — effort M — risk med — category: Ward/latency
  Why: the pack covers pre-filters and automata but not ReDoS. A backtracking pattern on a long adversarial command can hang the Ward, and a host timeout may fail open. Each rule declares an anchor literal; only rules whose anchor occurs are compiled and run, and `setitimer` at 80% of the host timeout emits a deny by itself.
  Done when: a 1 MB crafted command gets a deny in under the budget, and a differential fuzz against the full rule set shows no verdict differences.

- **Bind the Ward verdict cache to its owner and to script content** — SECURITY — value 5 — effort M — risk med — category: Ward/cache
  Why: memoised verdicts exist as an idea, but an agent in bypass mode can write files. If it can write the cache, or edit `build.sh` after `bash build.sh` was approved, the memo becomes a bypass. Cache entries are keyed on the content hash of any local script the command runs and checked against a user-only MAC.
  Done when: a test that edits an approved script, or hand-writes a cache line, gets a fresh full-Ward run and a ledger note.

- **Pin absolute interpreter and entry paths in hook commands, and verify them off the critical path** — SECURITY — value 4 — effort S — risk low — category: hooks/supply chain
  Why: `plugin/bin/fm` and `plugin/bin/sampo` resolve through `PATH` and launcher layers. A repo `.envrc` or a pyenv shim can shadow them, which costs spawn time and opens a hijack. Install writes absolute paths plus a hash. SessionStart re-checks the hash in the background and `sampo doctor` names a stale pin after a Python upgrade.
  Done when: a shadow `python3` earlier on `PATH` is never executed by a hook, and a stale pin falls back to a guard-intact path with one doctor line.

- **Read hook payloads through a bounded streaming reader** — PERFORMANCE — value 3 — effort S — risk low — category: hooks/payload
  Why: PostToolUse stdin carries whole tool results, and `json.loads` of megabytes is wasted work for hooks that need only `tool_name` and a few fields. A prefix reader with a hard cap (say 256 KB, truncation flagged) also removes a memory-pressure stall.
  Done when: bench p95 for a 5 MB payload is within 10% of a 5 KB one, and the Ward still sees the full command field.

- **Run critical-path tomography on recorded traffic** — PERFORMANCE — value 4 — effort M — risk low — category: hooks/measurement
  Why: hooks on one event run in parallel, so summed milliseconds overstate felt delay and only the slowest sets it. Leave-one-out replay of recorded payloads finds which hook is the max per event, so effort goes to that one.
  Done when: `sampo hooks tomo` prints, per event, the hook whose removal cuts p95 most, and the top fix is filed as a task.

- **Weight hook budgets by felt position** — FEATURE — value 4 — effort S — risk low — category: user value/hooks
  Why: the delay before the model starts (UserPromptSubmit, SessionStart) is felt far more than a PostToolUse during a long run. Budgets are set per event on that basis, and the scorecard reports misses against them.
  Done when: a UserPromptSubmit budget of 50 ms is enforced by the bench, PostToolUse gets a looser one, and the Ward is exempt from relaxing either.

- **Add a per-hook circuit breaker for non-guard hooks** — FEATURE — value 4 — effort M — risk low — category: hooks/resilience
  Why: one slow enrichment hook can tax every call. After three over-budget runs it is skipped for N minutes, probed half-open, and reported once ("context hook paused: 1.4 s"). The Ward and guard canary are never breakable.
  Done when: a synthetic 2 s hook is skipped from the fourth call, the Ward still runs every call, and the pause shows in `sampo doctor`.

- **Authenticate the warm-daemon socket and fall back to the in-process Ward** — SECURITY — value 4 — effort M — risk med — category: daemon/security
  Why: the resident-daemon ideas are listed, but not what happens if another local process answers, or the daemon dies. Hooks check `SO_PEERCRED` plus a per-session nonce, and any error runs the cold full Ward, never allow.
  Done when: killing the daemon mid-session still produces refusals on the refusal corpus, and a wrong-UID client is rejected.

- **Use unchecked-hash `.pyc` for release installs only** — PERFORMANCE — value 2 — effort S — risk med — category: hooks/startup
  Why: a stat and mtime check per imported module adds up across the hook path. In a dev checkout the tower edits hook sources and stale bytecode would silently run old guard code, so the mode needs a version stamp that refuses to load on mismatch.
  Done when: the bench shows a measurable drop on release installs, and editing a source in a dev checkout never serves stale code.

- **Count hooks saved per calling card** — FEATURE — value 3 — effort S — risk low — category: user value/hooks
  Why: each macro verb replaces N tool calls, so it also removes N rounds of hooks (T-3867). Reporting hook-ms and hook-tokens saved turns the lean case into a per-card figure.
  Done when: a card's lift record includes hooks avoided per use, and `sampo scorecard` sums it weekly.

- **Cut fsync from hook-path ledger appends and sync at Stop** — PERFORMANCE — value 3 — effort S — risk med — category: hooks/I-O
  Why: group-commit is listed, but per-call fsync on the hook path is a separate tail-latency source on a hardened-kernel box. Append with a hash chain per line, then one fsync at Stop and on a timer. A crash can lose at most the unsynced tail, and the chain makes that detectable.
  Done when: the hook path makes 0 fsync calls (traced), and a kill -9 test shows a chain break only at the tail.

- **Shell-embedded Ward** — SECURITY — value 4 — effort L — risk high — category: Ward/wild
  Why: wild; assumption: the host's Bash tool honours an env hook such as `BASH_ENV`. The shell is already starting for every command, so a small checker inside it vets the final expanded command with no extra process, and defends against rewriting hooks.
  Done when: the refusal corpus passes with the PreToolUse Ward off and the shell checker on, with no extra `execve`.

- **Autotune the hook strategy at install** — PERFORMANCE — value 3 — effort M — risk med — category: hooks/wild
  Why: wild. Spawn cost, disk and Python start-up differ per machine. Install measures them and picks bare scripts, a zipapp, or a daemon, writes the choice to `sampo doctor`, and re-measures on `sampo update`.
  Done when: two machines with different measured spawn costs choose different tiers, and every tier passes the same guard-parity test.

- **Add a snappiness dial** — FEATURE — value 3 — effort S — risk low — category: user value
  Why: one setting (snappy, balanced, thorough) maps to optional-hook sets and budgets. The Ward and its canary are fixed and not part of the dial.
  Done when: switching to snappy drops optional hook-ms by the configured amount, and a guard-parity test passes at every setting.

Next question: what is the actual p95 of each hook per event on this user's box, split by payload size and by lanes live, so the felt-position budgets can be set from data rather than guessed?
Next question: if the host fails open on a hook timeout or crash, which Sampo hooks depend on that default today, and has anyone run each of them with an induced timeout?
