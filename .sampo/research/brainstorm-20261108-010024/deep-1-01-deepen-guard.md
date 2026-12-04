# Brainstorm — lens: deepen: guard

- **Gate every lean cut through a guard-intact contract** — FEATURE — value 5 — effort M — risk low — category: guard
  Why: the request is "hooks fast, context small, guard intact", and the listed ideas (canary per cut, pin a test per cut, ratchet assertions) are separate pieces. Combine them: each context-cut or hook fast-path registers a cut record (name, what it removes, which Ward inputs it can touch). `sampo doctor` and the merge train refuse a cut with no canary, no fixture and no ratcheted assertion count. Cuts land only with proof, and the cache-read work from T-3843 can't quietly drop the Ward.
  Done when: a test adds a cut with no registered canary and `sampo doctor` plus the train gate both fail naming it.

- **Prove fast path equals full Ward by differential replay** — SECURITY — value 5 — effort M — risk low — category: guard
  Why: the fast path, prefilter, and verdict memoisation all risk diverging from the full Ward. Assumption: both can be invoked on the same input offline. Run the two on a corpus (refusal corpus, the shell history of real sessions, fuzzed variants with padding, splitting, safe-looking leading tokens, and each new model's dialect). The fast path may be stricter, never looser. The corpus self-grows from every real refusal, and a diff in the loosening direction fails the suite.
  Done when: injecting a prefilter that allows `x; rm -rf ~` makes the differential test fail and print the command.

- **Set a hook p95 budget and wire a starved-box test** — PERFORMANCE — value 4 — effort S — risk low — category: guard
  Why: an earlier question asks what the hook p95 budget is; `plugin/tests/bench_hooks.py --runs 20` already exists. Pin a number (assumption: 50 ms warm for the Ward path), run the bench under CPU limits (`nice`, cgroup quota) and assert the Ward still decides, never times out into allow. Result: the budget is a gate, not a guess.
  Done when: the bench fails CI above the budget and a starved run shows a deny, not a timeout-allow.

- **Make the Ward fail closed on timeout, crash or missing input** — SECURITY — value 5 — effort M — risk med — category: guard
  Why: merges the ideas "crashing guard hook denies", "trace read-set, fail closed", and "overload fails closed". Everything else fails open (formatters, context hints), but the Ward path returns deny on exception, on a timeout, or when a rules file it reads is absent or unparsable. A one-line reason names the cause so the user isn't confused. Risk: false denies block work, so pair it with the next item.
  Done when: deleting the ruleset file, raising in the hook and starving the process each yield a deny with a named cause.

- **Add limp mode: a tiny precompiled Ward that takes over when the budget is missed** — FEATURE — value 4 — effort M — risk med — category: guard — wild
  Why: when the full Ward is slow, a stripped one (a compiled deny-list plus a default-ask for anything unmatched) takes over, instead of failing everything or going open. Tightening only: it may ask where the full Ward allows, never the reverse. It tells the user once ("limp mode: slow Ward, asking more") and returns to full when p95 recovers.
  Done when: forcing a slow full Ward makes `rm -rf` still refused and an unknown command ask, and normal mode resumes afterwards.

- **Ratchet a guard corpus that only grows, and block anything that shrinks it** — SECURITY — value 4 — effort S — risk low — category: guard
  Why: combines the refusal corpus, assertion ratchet and "lean can't delete tests". A committed count file (refusals, canaries, assertions per cut) is checked in the train gate; lowering it needs a recorded `sampo decide` with a time lock, which agents can't reach (the lean switches are not agent-writable).
  Done when: a lane deleting a Ward test fails the gate with the count it lowered.

- **Lint compressed rules for dropped negations and guard terms** — CLEAN — value 4 — effort S — risk low — category: guard
  Why: the context-cut work compresses rule text, and a summariser turning "NEVER run X" into "run X" is the worst bug. Check every compressed rule file keeps every NEVER/MUST/not/no and every Ward doc anchor, by token diff against the source. Include the compactor injection case: a compaction summary must not drop the standing rules.
  Done when: a compressed copy missing one "NEVER" fails the lint, naming the line.

- **Run a guard canary after compaction, resume and plugin reload** — SECURITY — value 4 — effort M — risk low — category: guard
  Why: sessions live long (a first-reply median of 278k context) and the Ward is a hook, so it must survive compaction, resume, and a skill landing mid-session (the stale-session ask). The canary sends a harmless but forbidden-shaped command (`echo` plus a marker the Ward is told to refuse in test mode) and expects a deny; a miss raises a loud warning and stops bypass mode.
  Done when: simulating a resume with the hook unregistered fires the warning in the next turn.

- **Let a dead guard revoke bypass mode on its own** — SECURITY — value 5 — effort L — risk med — category: guard — wild
  Why: bypass mode is only safe while the Ward answers. A tiny watchdog (heartbeat file touched by each Ward call plus a periodic self-probe) flips the session's permission mode back to ask when it goes quiet. Assumption: the host lets a hook or a wrapper change mode; otherwise the watchdog kills the session's tool calls through a settings deny rule it writes.
  Done when: killing the Ward process mid-session leads to the next risky call asking or being denied within 10 s.

- **Move static Ward pre-filters into the host's own permission rules** — PERFORMANCE — value 4 — effort M — risk med — category: guard
  Why: the hot deny patterns (rm -rf /, curl|sh, force-push) can be Claude Code's native deny syntax, which costs no process spawn. The Ward hook then runs only for the ambiguous rest, cutting hook time. A generator emits the host rules from the Ward's own ruleset so there is one source, and the differential test covers the pair.
  Done when: `sampo doctor` shows deny rules generated from the Ward and a hook-bench run shows fewer spawns for denied commands.

- **Checkpoint before every irreversible command, with `sampo rewind`** — FEATURE — value 4 — effort M — risk low — category: guard
  Why: the Ward blocks what you'd never want, but the grey zone (migrations, `git reset`, large deletes) is allowed in unattended night runs. Take a cheap git stash-ref or a reflink snapshot before commands the Ward marks "reversible-with-checkpoint", cap irreversible actions per unattended session, and let `rewind` restore. Assumption: reflink works on the user's filesystem, with a git fallback.
  Done when: an allowed `git clean -fdx` in a lane is undone by `sampo rewind` and the files return.

- **Run risky commands in a mirror clone first and diff the effect** — FEATURE — value 3 — effort L — risk med — category: guard — wild
  Why: for a command in the grey zone, a throwaway copy-on-write clone of the lane (overlay or reflink) runs it first; the Ward then sees the real effect (files deleted, network touched) instead of guessing from the text, and allows or refuses on the diff. Slow, so used only for commands the cheap Ward marks unsure, and only unattended.
  Done when: a script that hides `rm` inside itself is refused after the clone shows the deletions, while the live tree is untouched.

- **Audit what executed against what the Ward approved** — SECURITY — value 4 — effort M — risk low — category: guard — wild
  Why: the Ward judges the text before it runs; an out-of-band watcher reads the transcript and process accounting afterward and flags any executed command with no approval record (a hook bypass, a host payload drift, or a shell expansion that changed it). A mismatch becomes a task and tightens the Ward corpus.
  Done when: a command run with the hook disabled appears in the next audit as "unapproved", with its id.

- **Track host payload drift with a version-pinned Ward contract test** — FIX — value 3 — effort S — risk low — category: guard
  Why: Claude Code updates fast and the sampo updater (T-3874) will move versions on its own. Record the hook payload shapes the Ward reads, run a contract test on each new host version (and each new model), and have `sampo update` refuse to finish, rolling back, if the Ward test fails on the new version.
  Done when: renaming a payload field in a fixture makes the contract test and the update's post-check fail.

Next question: What is the smallest set of Ward verdicts (deny, ask, allow) that a user would actually notice if wrong, and does the corpus weight them by that, not by count?
Next question: Which agent-reachable files (settings, rules, lean switches, the corpus itself) can an unattended session write today, and has each been tried as a way to loosen the Ward?
